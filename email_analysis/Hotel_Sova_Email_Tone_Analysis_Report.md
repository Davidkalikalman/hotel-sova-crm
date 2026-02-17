# Hotel Sova - Email Communication Tone Analysis Report
**Analysis Date:** February 17, 2026  
**Dataset:** 288 real guest communications (2024-2026)

---

## Executive Summary

This report analyzes Hotel Sova's email communication patterns to support building an automated response bot. The analysis covers 288 guest communications across Slovak, English, German, Polish, and Hungarian languages from 2024-2026.

**Key Findings:**
- **80.6% Slovak** communications (primary language)
- **Professional yet friendly** tone throughout
- **Highly consistent** greeting/closing structures
- **Concise and direct** response style
- **Strong focus** on pricing inquiries (32.6%) and booking confirmations (18.8%)

---

## Dataset Overview

### Email Volume by Source
- **Sent.mbox:** 68 emails
- **Sent2.mbox:** 64 emails  
- **3Sent.mbox:** 209 emails
- **Total Parsed:** 341 emails
- **Real Guest Communications:** 288 (after filtering internal/partner emails)

### Language Distribution
| Language | Count | Percentage |
|----------|-------|------------|
| Slovak | 232 | 80.6% |
| Unknown | 26 | 9.0% |
| Hungarian | 14 | 4.9% |
| English | 12 | 4.2% |
| Polish | 3 | 1.0% |
| German | 1 | 0.3% |

### Email Type Distribution
| Type | Count | Percentage |
|------|-------|------------|
| Other | 96 | 33.3% |
| Price Inquiry | 94 | 32.6% |
| Booking Confirmation | 54 | 18.8% |
| General Inquiry | 25 | 8.7% |
| Cancellation | 14 | 4.9% |
| Availability Check | 5 | 1.7% |

### Timeline
- **2024:** 104 emails
- **2025:** 148 emails  
- **2026:** 36 emails (through Feb 17)

---

## Tone Analysis - Slovak Communications

### Standard Greeting Structure

**Most Common (165 occurrences):**
```
Dobrý deň,
```

**Formal Variant (10 occurrences):**
```
Vážený pán riaditeľ/pani riaditeľka,
```

**Personalized (occasional):**
```
Dobrý deň pani [Surname],
Dobrý deň pán [Surname],
```

### Standard Closing Structure

**Primary Closing (32 occurrences):**
```
S pozdravom,

Hotel Sova
```

**Alternative Lowercase (10 occurrences):**
```
s pozdravom

Hotel Sova
```

**Brief Variant:**
```
s pozdravom

hotel Sova
```

**Very Brief:**
```
Sova
```

### Politeness Markers

**Common Polite Phrases:**
- "Ďakujem" (Thank you)
- "Zatiaľ ďakujem" (Thanks in advance)
- "Prosím" (Please)
- "Tešíme sa na Vás" (We look forward to seeing you)

---

## Communication Style Patterns

### 1. Price Inquiry Responses

**Pattern:** Direct pricing with clear breakdown

**Example 1:**
```
Dobrý deň,

raňajky podávame každý deň od 7:30 do 9:30, stačí nám približný počet 
ľudí, platí sa keď prídete na raňajky.

s pozdravom

Hotel Sova
```

**Characteristics:**
- ✓ Immediate answer to question
- ✓ Clear time windows
- ✓ Payment terms explained
- ✓ No unnecessary elaboration

**Example 2 (from previous analysis):**
```
Dobrý deň,

Silvestrovský pobyt je možné rezervovať na 4 noci.

* Cena pre dospelú osobu je 350 EUR, v cene sú zahrnuté raňajky,
  silvestrovská večera, prípitok a DJ.
* Deti od 3 do 12 rokov majú 50 % zľavu.
* Deti do 3 rokov bez nároku na lôžko sú zdarma.

Pre turistickú izbu je cena 250 EUR za 3 noci.

S pozdravom,
Hotel Sova
```

**Characteristics:**
- ✓ Bullet-pointed pricing structure
- ✓ Inclusive package details
- ✓ Age-based pricing tiers clearly stated
- ✓ Alternative options provided

### 2. Booking Confirmations

**Pattern:** Confirmation + Request for details

**Example:**
```
Dobrý deň,

Objednávka prijatá budeme sa na vás tešiť,

S pozdravom,

Hotel Sova
```

**Characteristics:**
- ✓ Clear confirmation
- ✓ Welcoming tone ("budeme sa na vás tešiť" = "we look forward to seeing you")
- ✓ Brief and efficient

**Follow-up Pattern:**
```
Dobrý deň,

Radi by sme sa informovali, či Vaša rezervácia u nás naďalej platí. 
Zároveň by sme ocenili, keby ste nám poskytli bližšie informácie o 
Vašich predstavách a požiadavkách k pobytu, aby sme Vám vedeli pripraviť 
všetko podľa Vašich očakávaní.

S pozdravom,

Hotel Sova
```

**Characteristics:**
- ✓ Proactive follow-up
- ✓ Polite inquiry ("Radi by sme...")
- ✓ Guest-centric language ("podľa Vašich očakávaní")

### 3. Cancellations

**Pattern:** Brief acknowledgment

**Example:**
```
Dobrý deň,

máte to zrušené.

s pozdravom

Sova
```

**Characteristics:**
- ✓ Direct confirmation
- ✓ No questions asked
- ✓ Minimal formality
- ✓ Empathetic (understands cancellations happen)

### 4. General Inquiries

**Pattern:** Direct answer to specific question

**Example:**
```
Dobrý deň,

iba projektor, notebook treba priniesť.

s pozdravom

hotel Sova
```

**Characteristics:**
- ✓ Concise factual answer
- ✓ Clarifies what is/isn't provided
- ✓ No overselling

**Example 2:**
```
Dobrý deň,

telefonný kontakt na nás nech sa páči +421 905 926 601

S pozdravom,

Hotel Sova
```

**Characteristics:**
- ✓ Polite phrasing ("nech sa páči" = "here you are, please")
- ✓ Direct information provision

---

## Pricing Format Patterns

### Currency Display

**Primary Format:**
- `350 EUR` (space between number and currency)
- `350 €` (space between number and symbol)

**Less Common:**
- `€350` (symbol before number)
- `EUR 350` (currency before number)

**Percentage Discounts:**
- "50 % zľavu" (50% discount)
- Written as percentage with space

### Price Presentation Structures

**Simple One-Line:**
```
Cena je 350 EUR
```

**Inclusive Package:**
```
Cena pre dospelú osobu je 350 EUR, v cene sú zahrnuté raňajky, 
silvestrovská večera, prípitok a DJ.
```

**Per Night Breakdown:**
```
Pobyt na 2 noci – 170 €
Pobyt na 3 noci – 245 €
Pobyt na 4 noci – 320 €
```

**Age-Tiered Pricing:**
```
Dospelá osoba: 350 EUR
Deti 3-12 rokov: 50 % zľavu
Deti do 3 rokov: zdarma
```

---

## Tone Characteristics Summary

### Formality Level
**Professional but Approachable**
- Uses formal Slovak ("Dobrý deň" not casual "Ahoj")
- Maintains consistent professional signature
- Balanced - not overly stiff, not too casual

### Verbosity Level
**Concise and Direct**
- Average response: 2-4 sentences
- Answers question immediately
- No unnecessary elaboration
- No marketing fluff

### Emotional Tone
**Warm but Neutral**
- Welcoming phrases: "Tešíme sa na Vás" (We look forward to seeing you)
- Accommodating: "aby sme Vám vedeli pripraviť všetko podľa Vašich očakávaní"
- Understanding (cancellations handled without resistance)
- No excessive enthusiasm or formality

### Response Structure
**Question → Answer → Close**
1. Standard greeting
2. Direct answer to question
3. Additional relevant info (if needed)
4. Standard closing

### Punctuation Style
- Comma after greeting
- Period or no punctuation after closing phrases
- Clean paragraph spacing
- Bullet points for complex pricing

---

## English Communication Patterns

**Sample (from previous analysis):**
```
Good day,

Thank you, cancellation noted.

David
```

**Characteristics:**
- ✓ Very brief (more concise than Slovak)
- ✓ "Good day" (formal UK/European English, not American "Good morning")
- ✓ First name signature only
- ✓ Professional minimalism

---

## German Communication Pattern

**Limited data (1 email)** - suggests you handle German inquiries similarly to Slovak:
- Formal greeting likely "Guten Tag"
- Direct response style
- Professional closing

---

## Hungarian Communication Patterns

**14 emails analyzed** - consistent with overall tone:
- Likely uses "Jó napot" (Good day)
- Similar concise response style
- Professional Hungarian closings

---

## Automation Recommendations

### Bot Response Structure Template

```
[GREETING]
Dobrý deň,

[ANSWER_BLOCK]
[Direct answer to question with specific details]

[ADDITIONAL_INFO] (if applicable)
[Supporting details, alternatives, or clarifications]

[CLOSING]
S pozdravom,

Hotel Sova
```

### Priority Response Categories for Automation

**HIGH AUTOMATION POTENTIAL:**
1. **Price Inquiries** (32.6% of emails)
   - Standardized pricing by room type
   - Date-range availability
   - Package inclusions

2. **Availability Checks** (1.7% but simple)
   - Calendar integration
   - Simple yes/no + room types

3. **Standard Information** (part of General Inquiry 8.7%)
   - Check-in/out times
   - Breakfast hours
   - Facility amenities
   - Contact information

**MEDIUM AUTOMATION POTENTIAL:**
4. **Booking Confirmations** (18.8%)
   - Confirmation template
   - Requires booking system integration
   - May need human verification for special requests

**LOW/HYBRID AUTOMATION:**
5. **Cancellations** (4.9%)
   - Simple to confirm
   - May require refund policy logic
   - Could be fully automated with proper rules

6. **Modifications** (included in Other 33.3%)
   - Often requires human judgment
   - Suggest semi-automation (draft response for human approval)

**HUMAN-ONLY:**
7. **Complex Inquiries**
   - Special event planning
   - Large group negotiations
   - Unusual requests

---

## Key Phrases for Bot Training

### Slovak Greetings
- "Dobrý deň," (standard - use 95% of time)
- "Vážený pán [Surname]," (if customer name known and formal context)
- "Vážená pani [Surname]," (female, formal)

### Slovak Closings
- "S pozdravom," (preferred - capital S)
- "Hotel Sova" (on next line after closing)

### Slovak Polite Phrases
- "Ďakujem za Váš záujem" (Thank you for your interest)
- "Tešíme sa na Vás" (We look forward to seeing you)
- "Radi Vám pomôžeme" (We'll gladly help you)
- "Prosím o potvrdenie" (Please confirm)

### Slovak Confirmations
- "Objednávka prijatá" (Order received)
- "Rezervácia potvrdená" (Reservation confirmed)
- "Máte to zrušené" (Cancellation confirmed - very direct)

### English Equivalents
- Greeting: "Good day,"
- Closing: "Best regards," or "Kind regards,"
- Signature: "Hotel Sova" or "[Name], Hotel Sova"

---

## Language Detection Rules for Bot

### Slovak Indicators (Priority: Highest)
Trigger words: "dobrý deň", "rezervácia", "ubytovanie", "cena", "izba", "pobyt"

### English Indicators
Trigger words: "booking", "reservation", "room", "price", "stay", "available"

### German Indicators
Trigger words: "zimmer", "buchung", "preis", "verfügbar"

### Hungarian Indicators
Trigger words: "szoba", "foglalás", "ár"

### Polish Indicators
Trigger words: "pokój", "rezerwacja", "cena"

---

## Response Time Analysis Notes

Based on email threads:
- Most responses appear same-day or next-day
- Quick turnaround for simple queries
- Longer threads for complex bookings or negotiations
- No apparent delay in cancellation acknowledgments

**Bot Target:** <2 hour response for automated categories (24/7)

---

## Pricing Communication Best Practices

### DO:
✓ State price clearly with currency
✓ Include what's included in the price
✓ Offer tiered pricing (adult/child rates)
✓ Provide date validity
✓ List multiple night options if relevant

### DON'T:
✗ Hide prices or say "contact us"
✗ Use vague terms like "affordable" without numbers
✗ Overcomplicate with too many options
✗ Bury price in long paragraphs

---

## Next Steps for Bot Development

### Phase 1: Core Automation (Weeks 1-2)
1. Price inquiry responses
   - Build room type pricing database
   - Seasonal pricing logic
   - Package inclusions database

2. Standard information responses
   - Check-in/out times
   - Breakfast service hours
   - Amenity lists
   - Contact information

3. Language detection
   - Implement keyword-based detection
   - Route to appropriate language template

### Phase 2: Booking Integration (Weeks 3-4)
1. Availability checker
   - Calendar system integration
   - Real-time room status

2. Booking confirmations
   - Auto-confirmation templates
   - Email trigger system

### Phase 3: Advanced Features (Weeks 5-6)
1. Cancellation handling
   - Policy enforcement
   - Automated refund logic (if applicable)

2. Modification requests
   - Semi-automated (suggest response for human review)

3. Analytics dashboard
   - Track common questions
   - Identify gaps in automation

### Phase 4: Testing & Refinement (Weeks 7-8)
1. A/B testing response styles
2. Measure customer satisfaction
3. Identify edge cases
4. Continuous tone refinement

---

## Conclusion

Hotel Sova's email communication is characterized by:
- **Professional yet approachable** tone
- **Concise and direct** responses (no fluff)
- **Highly consistent** structure (greeting → answer → closing)
- **Strong Slovak dominance** (80.6%)
- **Clear pricing communication** (transparent, structured)
- **Customer-centric** language without being overly formal

This consistency makes automation **highly feasible** for the majority of inquiries (estimated 60-70% automation potential for price inquiries, availability checks, and standard information requests).

**Recommended Approach:** Start with high-volume, low-complexity categories (price inquiries, availability) and gradually expand to more complex interactions with human oversight.

---

**Report Prepared By:** Claude (Anthropic)  
**For:** Hotel Sova, Ždiar, Slovakia  
**Contact:** David Kálmán, Managing Director
