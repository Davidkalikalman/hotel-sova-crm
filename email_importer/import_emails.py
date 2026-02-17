#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hotel Sova - Email Importer for Krayin CRM
Parses .eml and .mbox files and imports them into Krayin CRM database

Usage:
    python import_emails.py [--dry-run] [--source eml|mbox|all]
"""

import os
import re
import sys
import email
import mailbox
import argparse
import mysql.connector

# Force UTF-8 output on Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')
from email.header import decode_header
from email.utils import parseaddr, parsedate_to_datetime
from datetime import datetime
from pathlib import Path

# ─── CONFIG ──────────────────────────────────────────────────────────────────

DB_CONFIG = {
    'host':     os.environ.get('DB_HOST', 'localhost'),
    'port':     int(os.environ.get('DB_PORT', 3306)),
    'database': os.environ.get('DB_DATABASE', 'krayin'),
    'user':     os.environ.get('DB_USERNAME', 'krayin'),
    'password': os.environ.get('DB_PASSWORD', ''),
}

BASE_DIR      = Path(__file__).parent.parent
EML_DIR       = Path(os.environ.get('EML_DIR', str(BASE_DIR / 'megaubytovanie')))
MBOX_FILES    = [
    BASE_DIR / 'Sent.mbox',
    BASE_DIR / 'Sent2.mbox',
    BASE_DIR / '3Sent.mbox',
]
HOTEL_EMAIL   = os.environ.get('HOTEL_EMAIL', 'frontdesk@example.com')
HOTEL_NAME    = os.environ.get('HOTEL_NAME', 'Hotel Sova')
ADMIN_USER_ID = 1   # Krayin seeded admin user

# ─── KEYWORD PATTERNS ────────────────────────────────────────────────────────

CATEGORY_PATTERNS = {
    'price_inquiry': [
        r'cen[ay]\b', r'cenník', r'price', r'rate', r'koľko', r'how much',
        r'preis', r'cena\b', r'\beur\b', r'tarif',
    ],
    'booking_confirmation': [
        r'rezerv', r'booking', r'confirm', r'potvrden', r'reserv',
        r'buchung', r'foglal',
    ],
    'availability_check': [
        r'voln', r'available', r'availab', r'kapacit', r'free.*room',
        r'room.*free', r'máte.*izbu', r'izb[au].*voln',
    ],
    'cancellation': [
        r'cancel', r'storn', r'zrušen', r'zruš', r'storno',
    ],
    'general_inquiry': [
        r'inform', r'otázk', r'question', r'anfrag', r'info',
    ],
}

LANG_PATTERNS = {
    'sk': [r'\bdobrý\b', r'\bďakujem\b', r'\bprosím\b', r'\bizb[au]\b',
           r'\bubytovan', r'\bpozdrav', r'\bvážen'],
    'en': [r'\bthank\b', r'\bplease\b', r'\bregards\b', r'\broom\b',
           r'\bhello\b', r'\bdear\b'],
    'de': [r'\bdanke\b', r'\bbitte\b', r'\bsehr\b', r'\bzimmer\b',
           r'\bmit freundlichen\b'],
    'hu': [r'\bköszön', r'\btisztel', r'\bszoba\b', r'\bkérem\b'],
    'pl': [r'\bdziękuj', r'\bproszę\b', r'\bpokój\b', r'\bszanown'],
}

# ─── HELPERS ─────────────────────────────────────────────────────────────────

def decode_str(s):
    """Decode RFC2047-encoded email header."""
    if not s:
        return ''
    parts = decode_header(s)
    result = ''
    for part, charset in parts:
        if isinstance(part, bytes):
            result += part.decode(charset or 'utf-8', errors='replace')
        else:
            result += str(part)
    return result


def extract_body(msg):
    """Extract plain-text body from email message."""
    body = ''
    if msg.is_multipart():
        for part in msg.walk():
            ct = part.get_content_type()
            cd = str(part.get('Content-Disposition', ''))
            if ct == 'text/plain' and 'attachment' not in cd:
                payload = part.get_payload(decode=True)
                if payload:
                    charset = part.get_content_charset() or 'utf-8'
                    body = payload.decode(charset, errors='replace')
                    break
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            charset = msg.get_content_charset() or 'utf-8'
            body = payload.decode(charset, errors='replace')
    return body.strip()


def detect_language(text):
    """Detect email language from content."""
    text_lower = text.lower()
    scores = {}
    for lang, patterns in LANG_PATTERNS.items():
        score = sum(1 for p in patterns if re.search(p, text_lower))
        if score:
            scores[lang] = score
    return max(scores, key=scores.get) if scores else 'sk'  # default Slovak


def detect_category(subject, body):
    """Detect email category from subject and body."""
    text = (subject + ' ' + body).lower()
    for category, patterns in CATEGORY_PATTERNS.items():
        if any(re.search(p, text) for p in patterns):
            return category
    return 'other'


def parse_name_email(addr_str):
    """Parse 'Name <email>' format."""
    name, addr = parseaddr(decode_str(addr_str or ''))
    name = name.strip()
    addr = addr.strip().lower()
    return name or None, addr or None


def parse_date(date_str):
    """Parse email date to datetime."""
    try:
        return parsedate_to_datetime(date_str)
    except Exception:
        return datetime.now()


def is_hotel_email(addr):
    """Check if address belongs to hotel."""
    if not addr:
        return False
    hotel_domain = HOTEL_EMAIL.split('@')[-1] if '@' in HOTEL_EMAIL else ''
    return HOTEL_EMAIL in addr.lower() or (hotel_domain and hotel_domain in addr.lower())


def clean_name(name):
    """Extract first/last name."""
    if not name:
        return None, None
    parts = name.strip().split()
    if len(parts) == 1:
        return parts[0], None
    return parts[0], ' '.join(parts[1:])


# ─── EMAIL PARSER ────────────────────────────────────────────────────────────

class EmailRecord:
    __slots__ = ('subject', 'body', 'date', 'guest_name', 'guest_email',
                 'category', 'language', 'source_file', 'direction')

    def __init__(self):
        for attr in self.__slots__:
            setattr(self, attr, None)

    def __repr__(self):
        return (f"EmailRecord(guest={self.guest_email!r}, "
                f"cat={self.category!r}, lang={self.language!r})")


def parse_message(msg, source_file=''):
    """Parse a single email.Message into an EmailRecord."""
    rec = EmailRecord()
    rec.source_file = source_file

    from_name, from_addr = parse_name_email(msg.get('from', ''))
    to_name,   to_addr   = parse_name_email(msg.get('to', ''))

    rec.subject = decode_str(msg.get('subject', '(no subject)'))
    rec.body    = extract_body(msg)
    rec.date    = parse_date(msg.get('date', ''))

    # Determine guest (the non-hotel party)
    if is_hotel_email(from_addr):
        rec.direction   = 'outbound'
        rec.guest_name  = to_name
        rec.guest_email = to_addr
    elif is_hotel_email(to_addr):
        rec.direction   = 'inbound'
        rec.guest_name  = from_name
        rec.guest_email = from_addr
    else:
        # Internal / partner – skip
        return None

    if not rec.guest_email or '@' not in rec.guest_email:
        return None

    text = (rec.subject + ' ' + rec.body)
    rec.language = detect_language(text)
    rec.category = detect_category(rec.subject, rec.body)
    return rec


def load_eml_files(eml_dir):
    """Load all .eml files from a directory."""
    records = []
    eml_dir = Path(eml_dir)
    files   = list(eml_dir.glob('*.eml'))
    print(f"  📂 Found {len(files)} .eml files")

    for f in files:
        try:
            with open(f, encoding='utf-8', errors='replace') as fh:
                msg = email.message_from_file(fh)
            rec = parse_message(msg, source_file=f.name)
            if rec:
                records.append(rec)
        except Exception as e:
            print(f"  ⚠️  Skip {f.name}: {e}")

    return records


def load_mbox_files(mbox_files):
    """Load all emails from .mbox archives."""
    records = []
    for path in mbox_files:
        path = Path(path)
        if not path.exists():
            continue
        print(f"  📂 Reading {path.name}…")
        try:
            mbox = mailbox.mbox(str(path))
            for msg in mbox:
                rec = parse_message(msg, source_file=path.name)
                if rec:
                    records.append(rec)
        except Exception as e:
            print(f"  ⚠️  Error reading {path.name}: {e}")
    return records


# ─── DEDUPLICATION ───────────────────────────────────────────────────────────

def deduplicate(records):
    """Remove duplicate emails (same guest_email + subject + date)."""
    seen = set()
    unique = []
    for r in records:
        key = (r.guest_email, r.subject[:50], str(r.date.date()) if r.date else '')
        if key not in seen:
            seen.add(key)
            unique.append(r)
    return unique


# ─── KRAYIN DATABASE IMPORTER ────────────────────────────────────────────────

class KrayinImporter:
    def __init__(self, config, dry_run=False):
        self.dry_run = dry_run
        self.conn    = None
        self.cursor  = None
        if not dry_run:
            self.conn   = mysql.connector.connect(**config)
            self.cursor = self.conn.cursor(dictionary=True)

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.commit()
            self.conn.close()

    # ── persons (contacts) ──────────────────────────────────────────────────

    def get_or_create_person(self, name, email_addr):
        """Return existing person id or create new one."""
        if self.dry_run:
            return 1

        self.cursor.execute(
            "SELECT id FROM persons WHERE JSON_SEARCH(emails, 'one', %s) IS NOT NULL LIMIT 1",
            (email_addr,)
        )
        row = self.cursor.fetchone()
        if row:
            return row['id']

        import json as _json
        full_name   = name.strip() if name else email_addr.split('@')[0]
        now         = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        emails_json = _json.dumps([{"label": "work", "value": email_addr}])

        self.cursor.execute("""
            INSERT INTO persons
                (name, emails, user_id, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s)
        """, (full_name, emails_json, ADMIN_USER_ID, now, now))
        self.conn.commit()
        return self.cursor.lastrowid

    # ── leads ───────────────────────────────────────────────────────────────

    CATEGORY_TO_STAGE = {
        'price_inquiry':        1,   # New / Enquiry
        'availability_check':   1,
        'booking_confirmation': 2,   # Qualified
        'cancellation':         4,   # Lost
        'general_inquiry':      1,
        'other':                1,
    }

    def create_lead(self, rec, person_id):
        """Create a lead for this email record."""
        if self.dry_run:
            return 1

        stage_id = self.CATEGORY_TO_STAGE.get(rec.category, 1)
        title    = rec.subject[:191] if rec.subject else '(no subject)'
        now      = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        lead_date = rec.date.strftime('%Y-%m-%d') if rec.date else now[:10]

        self.cursor.execute("""
            INSERT INTO leads
                (title, description, lead_value, person_id,
                 lead_pipeline_id, lead_pipeline_stage_id, lead_source_id,
                 user_id, created_at, updated_at, expected_close_date)
            VALUES (%s, %s, 0, %s, 1, %s, 1, %s, %s, %s, %s)
        """, (title, rec.body[:1000] if rec.body else '',
              person_id, stage_id, ADMIN_USER_ID, now, now, lead_date))
        self.conn.commit()
        return self.cursor.lastrowid

    # ── activities (emails) ─────────────────────────────────────────────────

    def create_email_activity(self, rec, person_id, lead_id):
        """Create an email activity linked to person and lead."""
        if self.dry_run:
            return

        now      = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        act_date = rec.date.strftime('%Y-%m-%d %H:%M:%S') if rec.date else now

        self.cursor.execute("""
            INSERT INTO activities
                (type, title, comment, is_done, user_id, created_at, updated_at, schedule_from)
            VALUES ('email', %s, %s, 1, %s, %s, %s, %s)
        """, (rec.subject[:191], rec.body[:2000] if rec.body else '',
              ADMIN_USER_ID, now, now, act_date))
        self.conn.commit()
        activity_id = self.cursor.lastrowid

        # Link to lead
        self.cursor.execute("""
            INSERT INTO lead_activities (lead_id, activity_id)
            VALUES (%s, %s)
        """, (lead_id, activity_id))

        # Link to person
        self.cursor.execute("""
            INSERT IGNORE INTO person_activities (person_id, activity_id)
            VALUES (%s, %s)
        """, (person_id, activity_id))
        self.conn.commit()

    # ── email threads ────────────────────────────────────────────────────────

    def create_email_record(self, rec, person_id):
        """Store email in Krayin emails table."""
        if self.dry_run:
            return

        import json as _json, uuid as _uuid
        now  = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        sent = rec.date.strftime('%Y-%m-%d %H:%M:%S') if rec.date else now

        folder  = 'sent' if rec.direction == 'outbound' else 'inbox'
        from_j  = _json.dumps([{"name": HOTEL_NAME, "email": HOTEL_EMAIL}]) \
                  if rec.direction == 'outbound' \
                  else _json.dumps([{"name": rec.guest_name or '', "email": rec.guest_email}])
        replyto = _json.dumps([{"name": rec.guest_name or '', "email": rec.guest_email}])
        hotel_domain = HOTEL_EMAIL.split('@')[-1] if '@' in HOTEL_EMAIL else 'example.com'
        msg_id  = f"<import-{_uuid.uuid4().hex}@{hotel_domain}>"

        try:
            self.cursor.execute("""
                INSERT INTO emails
                    (subject, reply, source, user_type, name,
                     `from`, reply_to, folders,
                     message_id, person_id, created_at, updated_at)
                VALUES (%s, %s, 'email', 'person', %s,
                        %s, %s, %s,
                        %s, %s, %s, %s)
            """, (
                rec.subject[:191],
                rec.body[:65535] if rec.body else '',
                rec.guest_name or rec.guest_email,
                from_j,
                replyto,
                _json.dumps([folder]),
                msg_id,
                person_id,
                sent,
                now,
            ))
            self.conn.commit()
        except Exception:
            self.conn.rollback()

    # ── main import ─────────────────────────────────────────────────────────

    def import_records(self, records):
        stats = {'contacts': 0, 'leads': 0, 'activities': 0,
                 'emails': 0, 'skipped': 0}

        # Group by guest email to avoid duplicate leads per guest
        guest_leads = {}

        for i, rec in enumerate(records, 1):
            try:
                person_id = self.get_or_create_person(rec.guest_name, rec.guest_email)
                stats['contacts'] += 1

                # One lead per guest (use first email as lead title)
                if rec.guest_email not in guest_leads:
                    lead_id = self.create_lead(rec, person_id)
                    guest_leads[rec.guest_email] = lead_id
                    stats['leads'] += 1
                else:
                    lead_id = guest_leads[rec.guest_email]

                self.create_email_activity(rec, person_id, lead_id)
                stats['activities'] += 1

                self.create_email_record(rec, person_id)
                stats['emails'] += 1

                if i % 20 == 0:
                    print(f"    … processed {i}/{len(records)}")

            except Exception as e:
                print(f"  ⚠️  Error on record {i} ({rec.guest_email}): {e}")
                stats['skipped'] += 1
                if self.conn:
                    self.conn.rollback()

        return stats


# ─── MAIN ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description='Import hotel emails into Krayin CRM')
    parser.add_argument('--dry-run', action='store_true',
                        help='Parse only, do not write to database')
    parser.add_argument('--source', choices=['eml', 'mbox', 'all'], default='all',
                        help='Which email source to import (default: all)')
    args = parser.parse_args()

    print()
    print('=' * 60)
    print('  Hotel Sova – Email Importer for Krayin CRM')
    print('=' * 60)
    if args.dry_run:
        print('  ⚠️  DRY-RUN mode – no data will be written\n')

    # ── Load emails ──────────────────────────────────────────────────────────
    all_records = []

    if args.source in ('eml', 'all'):
        print('\n📧 Loading .eml files…')
        eml_records = load_eml_files(EML_DIR)
        print(f'  ✅ Loaded {len(eml_records)} valid emails from .eml files')
        all_records.extend(eml_records)

    if args.source in ('mbox', 'all'):
        print('\n📧 Loading .mbox archives…')
        mbox_records = load_mbox_files(MBOX_FILES)
        print(f'  ✅ Loaded {len(mbox_records)} valid emails from .mbox files')
        all_records.extend(mbox_records)

    # ── Deduplicate ──────────────────────────────────────────────────────────
    before = len(all_records)
    all_records = deduplicate(all_records)
    print(f'\n🔍 Deduplication: {before} → {len(all_records)} unique emails')

    # ── Stats preview ────────────────────────────────────────────────────────
    from collections import Counter
    cat_counts  = Counter(r.category for r in all_records)
    lang_counts = Counter(r.language for r in all_records)
    guests      = len(set(r.guest_email for r in all_records))

    print(f'\n📊 Dataset Summary:')
    print(f'  Total emails : {len(all_records)}')
    print(f'  Unique guests: {guests}')
    print(f'  Categories   : {dict(cat_counts)}')
    print(f'  Languages    : {dict(lang_counts)}')

    if args.dry_run:
        print('\n✅ Dry-run complete. Run without --dry-run to import.')
        return

    # ── Import ───────────────────────────────────────────────────────────────
    print(f'\n🚀 Importing into Krayin CRM…')
    importer = KrayinImporter(DB_CONFIG, dry_run=False)
    try:
        stats = importer.import_records(all_records)
    finally:
        importer.close()

    print(f'\n✅ Import complete!')
    print(f'  Contacts created : {stats["contacts"]}')
    print(f'  Leads created    : {stats["leads"]}')
    print(f'  Activities logged: {stats["activities"]}')
    print(f'  Emails stored    : {stats["emails"]}')
    print(f'  Skipped/errors   : {stats["skipped"]}')
    print(f'\n🌐 View results at: http://localhost:8080/admin')
    print('=' * 60)


if __name__ == '__main__':
    main()
