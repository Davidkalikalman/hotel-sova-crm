"""
Hotel Sova AI Service
────────────────────────────────────────────────────────────────
Flow:
  New email → IMAP sync → Krayin lead created
  → Krayin workflow fires webhook → POST /draft
  1. Classify email (spam / phishing / informational / reservation)
  2. Save classification note to lead
  3. If reservation → generate full reply draft and save as note
     Otherwise → stop (no draft generated)
"""

import os
import json
import logging
import pymysql
import yaml
import anthropic
from flask import Flask, request, jsonify

# ── logging ─────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger(__name__)

app = Flask(__name__)

# ── config from env ──────────────────────────────────────────
ANTHROPIC_API_KEY      = os.environ.get("ANTHROPIC_API_KEY", "")
DB_HOST                = os.environ.get("DB_HOST", "mysql")
DB_PORT                = int(os.environ.get("DB_PORT", 3306))
DB_NAME                = os.environ.get("DB_DATABASE", "krayin")
DB_USER                = os.environ.get("DB_USERNAME", "krayin")
DB_PASS                = os.environ.get("DB_PASSWORD", "")
HOTEL_DATA_PATH        = os.path.join(os.path.dirname(__file__), "hotel_data.yaml")
KRAYIN_ADMIN_USER_ID   = int(os.environ.get("KRAYIN_ADMIN_USER_ID", 1))

# Category metadata ─────────────────────────────────────────
CATEGORY_META = {
    "reservation": {
        "emoji":   "🏨",
        "label_sk": "REZERVÁCIA",
        "generate_draft": True,
    },
    "informational": {
        "emoji":   "ℹ️",
        "label_sk": "INFORMÁCIA",
        "generate_draft": False,
    },
    "spam": {
        "emoji":   "🗑️",
        "label_sk": "SPAM",
        "generate_draft": False,
    },
    "phishing": {
        "emoji":   "🚨",
        "label_sk": "PHISHING",
        "generate_draft": False,
    },
}


# ── helpers ──────────────────────────────────────────────────

def load_hotel_data() -> dict:
    with open(HOTEL_DATA_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_db():
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        db=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


def fetch_lead(lead_id: int) -> dict | None:
    """Return lead joined with person name and the linked email body."""
    sql = """
        SELECT
            l.id,
            l.title,
            l.description,
            l.lead_value,
            l.created_at,
            p.name        AS person_name,
            p.emails      AS person_emails,
            e.reply       AS email_body,
            e.id          AS email_id
        FROM leads l
        LEFT JOIN persons  p ON p.id = l.person_id
        LEFT JOIN emails   e ON e.lead_id = l.id
        WHERE l.id = %s
        ORDER BY e.id ASC
        LIMIT 1
    """
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute(sql, (lead_id,))
            row = cur.fetchone()
        conn.close()
        return row
    except Exception as e:
        log.error("DB fetch_lead error: %s", e)
        return None


def save_note(lead_id: int, title: str, body: str) -> int | None:
    """Insert an activity note and link it to the lead. Returns activity_id."""
    try:
        conn = get_db()
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO activities
                    (type, title, comment, is_done, user_id, created_at, updated_at)
                VALUES ('note', %s, %s, 1, %s, NOW(), NOW())
                """,
                (title, body, KRAYIN_ADMIN_USER_ID),
            )
            activity_id = cur.lastrowid
            cur.execute(
                "INSERT INTO lead_activities (lead_id, activity_id) VALUES (%s, %s)",
                (lead_id, activity_id),
            )
        conn.close()
        log.info("Saved note '%s' activity_id=%s for lead_id=%s", title, activity_id, lead_id)
        return activity_id
    except Exception as e:
        log.error("DB save_note error: %s", e)
        return None


def classify_email(subject: str, body: str, person_name: str) -> dict:
    """
    Ask Claude to classify the email.
    Returns {"category": str, "confidence": str, "reason": str}
    """
    if not ANTHROPIC_API_KEY:
        return {"category": "reservation", "confidence": "low", "reason": "AI not configured"}

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    system = (
        "You are an email classifier for Hotel Sova, a Slovak hotel. "
        "Classify the incoming email into exactly one category:\n"
        "  - reservation   : guest asking about availability, prices, booking, check-in/out, room types\n"
        "  - informational : general question, feedback, complaint, partnership, press inquiry\n"
        "  - spam          : unsolicited bulk email, ads, newsletters, SEO offers\n"
        "  - phishing      : impersonation, suspicious links, requests for credentials or money\n\n"
        "Respond with ONLY valid JSON (no markdown, no extra text):\n"
        '{"category": "<category>", "confidence": "high|medium|low", "reason": "<1 sentence in Slovak>"}'
    )

    text = f"Subject: {subject}\n\n{body or '(no body)'}"
    if person_name:
        text = f"From: {person_name}\n" + text

    try:
        msg = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=200,
            system=system,
            messages=[{"role": "user", "content": text}],
        )
        raw = msg.content[0].text.strip()
        log.info("classify_email raw response: %r", raw)

        # Extract JSON from potential markdown code block
        import re as _re
        json_match = _re.search(r"\{.*\}", raw, _re.DOTALL)
        if json_match:
            raw = json_match.group(0)

        result = json.loads(raw)
        if result.get("category") not in CATEGORY_META:
            result["category"] = "informational"
        return result
    except Exception as e:
        log.error("classify_email error: %s (raw=%r)", e, locals().get("raw", ""))
        return {"category": "informational", "confidence": "low", "reason": str(e)}


def build_system_prompt(hotel: dict) -> str:
    h        = hotel["hotel"]
    rooms    = hotel.get("rooms", {})
    included = hotel.get("included", [])
    child    = hotel.get("child_policy", {})
    packages = hotel.get("packages", {})
    special  = hotel.get("special_notes", "") or ""

    room_lines = []
    for key, r in rooms.items():
        avail = "✓ voľná" if r.get("available") else "✗ obsadená"
        note  = f" ({r['notes']})" if r.get("notes") else ""
        room_lines.append(
            f"  - {r['name_sk']}: {r['price_per_night']} EUR/noc  [{avail}]{note}"
        )

    pkg_lines = []
    for room_key, nights in packages.items():
        rname = rooms.get(room_key, {}).get("name_sk", room_key)
        pkg_lines.append(f"  {rname}:")
        for label, price in nights.items():
            pkg_lines.append(f"    {label}: {price} EUR")

    return f"""Si recepčná asistentka hotela {h['name']} ({h['location']}).
Odpisuješ e-maily hostí. VŽDY odpovedaj v jazyku, v ktorom hosť napísal.

═══ AKTUÁLNE IZBY A CENY ═══
{chr(10).join(room_lines)}

V cene je zahrnuté: {', '.join(included)}

═══ BALÍČKY (celková cena pobytu) ═══
{chr(10).join(pkg_lines)}

═══ CENNÍK DETÍ ═══
{child.get('note_sk', '')}

═══ ŠPECIÁLNE POZNÁMKY ═══
{special if special else '(žiadne)'}

═══ PRAVIDLÁ ODPOVEDÍ ═══
- Buď priateľská, stručná a profesionálna.
- Pozdrav: "Dobrý deň," (alebo "Vážený/á pán/pani [Priezvisko]," ak poznáš meno)
- Podpis: "{h['signature']}"
- Ak hosť pýta termín, ktorý je obsadený → ponúkni alternatívne dátumy alebo požiadaj
  o flexibilitu.
- Ak obsadenosť termínu nevieš (nie je v blocked_periods), napíš že overiš a odpíšeš.
- Nikdy nevymýšľaj ceny – použi len čísla z tohto promptu.
- Ak otázka nesúvisí s ubytovaním, zdvorilo presmeruj na telefón/email hotela.

Vygeneruj IBA text e-mailu (bez predmetu). Odpoveď musí byť hotová na odoslanie.
"""


def generate_draft(inquiry_text: str, person_name: str, hotel: dict) -> str:
    if not ANTHROPIC_API_KEY:
        return "(AI service not configured – missing ANTHROPIC_API_KEY)\n\n--- ORIGINAL ---\n" + inquiry_text

    client        = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    system_prompt = build_system_prompt(hotel)

    user_message = f"Hosť napísal:\n\n{inquiry_text}"
    if person_name:
        user_message = f"Meno hosťa: {person_name}\n\n" + user_message

    msg = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )
    return msg.content[0].text


# ── routes ───────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "hotel-sova-ai"})


@app.route("/draft", methods=["POST"])
def draft():
    """
    Krayin webhook → classify → (optionally) draft reply.
    Payload: { "lead_id": 123 }
    """
    data    = request.get_json(silent=True) or {}
    log.info("Webhook received: %s", json.dumps(data, default=str))

    lead_id = data.get("lead_id")
    if not lead_id:
        return jsonify({"error": "lead_id required"}), 400
    try:
        lead_id = int(lead_id)
    except (ValueError, TypeError):
        return jsonify({"error": "lead_id must be integer"}), 400

    # 1. Fetch lead + email body
    lead = fetch_lead(lead_id)
    if not lead:
        log.warning("Lead %s not found in DB", lead_id)
        return jsonify({"error": "lead not found"}), 404

    subject     = lead.get("title") or "(no subject)"
    body        = lead.get("email_body") or lead.get("description") or ""
    person_name = lead.get("person_name") or ""

    # Strip HTML tags for cleaner classification
    import re
    body_plain = re.sub(r"<[^>]+>", " ", body).strip()

    # 2. Classify
    log.info("Classifying email for lead_id=%s …", lead_id)
    clf = classify_email(subject, body_plain[:2000], person_name)
    category   = clf.get("category", "informational")
    confidence = clf.get("confidence", "low")
    reason     = clf.get("reason", "")
    meta       = CATEGORY_META[category]

    log.info("Classification: %s (%s) — %s", category, confidence, reason)

    # 3. Save classification note
    clf_title = f"{meta['emoji']} {meta['label_sk']} ({confidence})"
    clf_body  = f"Kategória: {meta['label_sk']}\nSpoľahlivosť: {confidence}\n\n{reason}"
    save_note(lead_id, clf_title, clf_body)

    # 4. Generate reply draft only for reservation emails
    if not meta["generate_draft"]:
        log.info("Lead %s classified as %s – skipping draft", lead_id, category)
        return jsonify({"status": "classified", "category": category, "lead_id": lead_id}), 200

    # Build full inquiry text for the draft
    inquiry_parts = [f"Predmet: {subject}"]
    if body_plain:
        inquiry_parts.append(body_plain)
    inquiry_text = "\n\n".join(inquiry_parts)

    try:
        hotel = load_hotel_data()
    except Exception as e:
        log.error("Failed to load hotel_data.yaml: %s", e)
        return jsonify({"error": "hotel_data.yaml load failed"}), 500

    log.info("Generating AI draft for lead_id=%s …", lead_id)
    try:
        draft_text = generate_draft(inquiry_text, person_name, hotel)
    except Exception as e:
        log.error("Claude API error: %s", e)
        return jsonify({"error": f"Claude API error: {e}"}), 500

    save_note(lead_id, "🤖 AI Draft – review before sending", draft_text)

    return jsonify({"status": "ok", "category": category, "lead_id": lead_id}), 200


@app.route("/reload", methods=["POST"])
def reload_config():
    """Verify hotel_data.yaml is valid (call after editing the file)."""
    try:
        data  = load_hotel_data()
        rooms = list(data.get("rooms", {}).keys())
        return jsonify({"status": "ok", "rooms": rooms}), 200
    except Exception as e:
        return jsonify({"status": "error", "detail": str(e)}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    log.info("Hotel Sova AI Service starting on port %s", port)
    app.run(host="0.0.0.0", port=port, debug=False)
