# Hotel Sova - Automated Response Templates
**Created:** February 17, 2026  
**Version:** 1.0

---

## Template Structure

All templates follow this structure:
```
[GREETING]
[ANSWER_BLOCK]
[ADDITIONAL_INFO] (optional)
[CLOSING]
[SIGNATURE]
```

---

## SLOVAK TEMPLATES (Primary - 80.6% of communications)

### 1. PRICE INQUIRY - Standard Room Rates

```
Dobrý deň,

Cena za {room_type} je {price} EUR za noc.

V cene sú zahrnuté:
* Raňajky
* Wi-Fi pripojenie
* Parkovanie
* {additional_amenities}

{special_pricing_note}

S pozdravom,

Hotel Sova
```

**Variables:**
- `{room_type}`: 2-lôžková izba / 3-lôžková izba / 4-lôžková izba
- `{price}`: numeric value
- `{additional_amenities}`: customizable list
- `{special_pricing_note}`: seasonal info, child rates, etc.

**Example:**
```
Dobrý deň,

Cena za 2-lôžkovú izbu je 85 EUR za noc.

V cene sú zahrnuté:
* Raňajky
* Wi-Fi pripojenie
* Parkovanie
* Prístup do detského ihriska

Deti od 3 do 12 rokov majú 50 % zľavu.
Deti do 3 rokov bez nároku na lôžko sú zdarma.

S pozdravom,

Hotel Sova
```

---

### 2. PRICE INQUIRY - Multi-Night Package

```
Dobrý deň,

Pre {room_type} ponúkame nasledovné ceny:

* Pobyt na 2 noci – {price_2n} EUR
* Pobyt na 3 noci – {price_3n} EUR
* Pobyt na 4 noci – {price_4n} EUR
* Pobyt na 5 nocí – {price_5n} EUR

V cene je zahrnuté ubytovanie s raňajkami.

{child_pricing}

S pozdravom,

Hotel Sova
```

**Variables:**
- `{room_type}`: room category
- `{price_Xn}`: price for X nights
- `{child_pricing}`: optional child discount text

---

### 3. AVAILABILITY CHECK - Available

```
Dobrý deň,

Áno, na Vámi zvolený termín {date_from} - {date_to} máme voľné:

* {room_type_1}
* {room_type_2}

Cena: {price} EUR za noc.

Prosíte si potvrdiť rezerváciu?

S pozdravom,

Hotel Sova
```

**Variables:**
- `{date_from}`: check-in date (DD.MM.YYYY)
- `{date_to}`: check-out date (DD.MM.YYYY)
- `{room_type_X}`: available room types
- `{price}`: price per night

---

### 4. AVAILABILITY CHECK - Not Available

```
Dobrý deň,

Bohužiaľ, na termín {date_from} - {date_to} sme už plne obsadení.

Môžeme Vám ponúknuť alternatívne termíny:
* {alternative_date_1}
* {alternative_date_2}

Alebo nás môžete kontaktovať neskôr pre prípadné uvoľnenie.

S pozdravom,

Hotel Sova
```

---

### 5. BOOKING CONFIRMATION - Simple

```
Dobrý deň,

Objednávka prijatá, budeme sa na Vás tešiť.

Rezervácia:
* Termín: {date_from} - {date_to}
* Izba: {room_type}
* Počet osôb: {guest_count}
* Cena: {total_price} EUR

Check-in: od 14:00 hod
Check-out: do 10:00 hod

S pozdravom,

Hotel Sova
```

---

### 6. BOOKING CONFIRMATION - Detailed with Request for Info

```
Dobrý deň,

Vaša rezervácia je prijatá.

Radi by sme sa informovali, či máte nejaké špeciálne požiadavky k pobytu, aby sme Vám vedeli pripraviť všetko podľa Vašich očakávaní.

Detaily rezervácie:
* Termín: {date_from} - {date_to}
* Izba: {room_type}
* Počet osôb: {guest_count}
* Cena: {total_price} EUR

Tešíme sa na Vás.

S pozdravom,

Hotel Sova
```

---

### 7. CANCELLATION - Simple Acknowledgment

```
Dobrý deň,

Máte to zrušené.

S pozdravom,

Hotel Sova
```

---

### 8. CANCELLATION - With Refund Info

```
Dobrý deň,

Vaša rezervácia je zrušená.

{refund_policy_text}

S pozdravom,

Hotel Sova
```

**Variables:**
- `{refund_policy_text}`: refund information based on cancellation policy

---

### 9. GENERAL INFO - Check-in/Check-out Times

```
Dobrý deň,

Check-in: od 14:00 hod
Check-out: do 10:00 hod

{additional_info}

S pozdravom,

Hotel Sova
```

---

### 10. GENERAL INFO - Breakfast Hours

```
Dobrý deň,

Raňajky podávame každý deň od 7:30 do 9:30.

{additional_breakfast_info}

S pozdravom,

Hotel Sova
```

---

### 11. GENERAL INFO - Contact Information

```
Dobrý deň,

Telefonný kontakt na nás nech sa páči: +421 905 926 601

Sme k dispozícii {availability_hours}.

S pozdravom,

Hotel Sova
```

---

### 12. GENERAL INFO - Facility Amenities

```
Dobrý deň,

{question_answer}

Naše zariadenie ponúka:
* {amenity_1}
* {amenity_2}
* {amenity_3}

{additional_details}

S pozdravom,

Hotel Sova
```

---

### 13. MODIFICATION REQUEST - Date Change

```
Dobrý deň,

Áno, dá sa zmeniť termín na {new_date_from} - {new_date_to}.

{availability_confirmation}

{price_difference_note}

Prosím o potvrdenie.

S pozdravom,

Hotel Sova
```

---

### 14. FOLLOW-UP - Reservation Confirmation Request

```
Dobrý deň,

Radi by sme sa informovali, či Vaša rezervácia u nás naďalej platí.

Rezervácia:
* Termín: {date_from} - {date_to}
* Izba: {room_type}

Prosím o potvrdenie do {deadline_date}.

S pozdravom,

Hotel Sova
```

---

### 15. UNABLE TO ACCOMMODATE - Complex Request

```
Dobrý deň,

Ďakujem za Váš dopyt.

Aby sme Vám mohli poskytnúť čo najpresnejšiu odpoveď, potrebujeme ďalšie informácie. Môžete nás kontaktovať telefonicky na +421 905 926 601?

S pozdravom,

Hotel Sova
```

---

## ENGLISH TEMPLATES (4.2% of communications)

### 1. PRICE INQUIRY

```
Good day,

The price for a {room_type} is {price} EUR per night.

Included in the price:
* Breakfast
* Wi-Fi
* Parking
* {additional_amenities}

{special_pricing_note}

Best regards,

Hotel Sova
```

---

### 2. AVAILABILITY CHECK - Available

```
Good day,

Yes, for your selected dates {date_from} - {date_to} we have available:

* {room_type_1}
* {room_type_2}

Price: {price} EUR per night.

Would you like to confirm the reservation?

Best regards,

Hotel Sova
```

---

### 3. BOOKING CONFIRMATION

```
Good day,

Your reservation is confirmed.

Details:
* Dates: {date_from} - {date_to}
* Room: {room_type}
* Guests: {guest_count}
* Total: {total_price} EUR

Check-in: from 14:00
Check-out: until 10:00

We look forward to welcoming you.

Best regards,

Hotel Sova
```

---

### 4. CANCELLATION

```
Good day,

Thank you, cancellation noted.

Best regards,

Hotel Sova
```

---

### 5. GENERAL INFO - Contact

```
Good day,

You can reach us at: +421 905 926 601

We are available {availability_hours}.

Best regards,

Hotel Sova
```

---

## GERMAN TEMPLATES (0.3% - minimal, but prepared)

### 1. PRICE INQUIRY

```
Guten Tag,

Der Preis für ein {room_type} beträgt {price} EUR pro Nacht.

Im Preis enthalten:
* Frühstück
* Wi-Fi
* Parkplatz
* {additional_amenities}

Mit freundlichen Grüßen,

Hotel Sova
```

---

### 2. BOOKING CONFIRMATION

```
Guten Tag,

Ihre Reservierung ist bestätigt.

Details:
* Termine: {date_from} - {date_to}
* Zimmer: {room_type}
* Gäste: {guest_count}
* Gesamt: {total_price} EUR

Check-in: ab 14:00 Uhr
Check-out: bis 10:00 Uhr

Wir freuen uns auf Sie.

Mit freundlichen Grüßen,

Hotel Sova
```

---

## HUNGARIAN TEMPLATES (4.9% of communications)

### 1. PRICE INQUIRY

```
Jó napot,

A {room_type} ára {price} EUR éjszakánként.

Az ár tartalmazza:
* Reggeli
* Wi-Fi
* Parkolás
* {additional_amenities}

Üdvözlettel,

Hotel Sova
```

---

### 2. BOOKING CONFIRMATION

```
Jó napot,

Foglalása megerősítve.

Részletek:
* Időpont: {date_from} - {date_to}
* Szoba: {room_type}
* Vendégek száma: {guest_count}
* Összesen: {total_price} EUR

Bejelentkezés: 14:00-tól
Kijelentkezés: 10:00-ig

Várjuk Önt.

Üdvözlettel,

Hotel Sova
```

---

## POLISH TEMPLATES (1.0% - minimal usage)

### 1. PRICE INQUIRY

```
Dzień dobry,

Cena za {room_type} wynosi {price} EUR za noc.

W cenie:
* Śniadanie
* Wi-Fi
* Parking
* {additional_amenities}

Pozdrawiam,

Hotel Sova
```

---

## CONDITIONAL LOGIC RULES

### Pricing Logic
```
IF customer_type == "family_with_children":
    INCLUDE child_pricing_text
    
IF booking_duration >= 3:
    OFFER multi_night_package
    
IF season == "high_season":
    USE high_season_rates
ELSE IF season == "low_season":
    USE low_season_rates
```

### Availability Logic
```
IF rooms_available > 0:
    USE availability_positive_template
    LIST available_room_types
ELSE:
    USE availability_negative_template
    SUGGEST alternative_dates
```

### Language Detection Logic
```
IF "dobrý deň" OR "rezervácia" OR "ubytovanie" IN email_body:
    language = "Slovak"
ELSE IF "booking" OR "reservation" OR "room" IN email_body:
    language = "English"
ELSE IF "zimmer" OR "buchung" IN email_body:
    language = "German"
ELSE IF "szoba" OR "foglalás" IN email_body:
    language = "Hungarian"
ELSE IF "pokój" OR "rezerwacja" IN email_body:
    language = "Polish"
ELSE:
    language = "Slovak" # default to primary language
```

---

## RESPONSE TIME GUIDELINES

### Automated (Immediate - <1 minute)
- Price inquiries (standard rates)
- Availability checks
- Standard information (check-in times, breakfast hours, contact)
- Simple cancellations

### Hybrid (Quick Draft - <30 minutes)
- Booking confirmations (after calendar check)
- Modification requests
- Multi-room inquiries

### Human Required (Manual)
- Complex group bookings
- Special event requests
- Complaints or issues
- Unusual requests outside standard templates

---

## TEMPLATE USAGE STATISTICS (Based on Analysis)

**Expected Usage Distribution:**
- Price Inquiry Templates: ~33% (most frequent)
- Booking Confirmation: ~19%
- General Info: ~9%
- Cancellation: ~5%
- Availability Check: ~2%
- Other/Complex: ~33% (requires human or hybrid approach)

---

## PERSONALIZATION VARIABLES

### Guest Information
- `{guest_name}`: Guest full name
- `{guest_surname}`: Guest surname for formal address
- `{guest_count}`: Number of guests
- `{adult_count}`: Number of adults
- `{child_count}`: Number of children
- `{child_ages}`: Ages of children (for pricing)

### Booking Details
- `{date_from}`: Check-in date (DD.MM.YYYY format)
- `{date_to}`: Check-out date (DD.MM.YYYY format)
- `{night_count}`: Number of nights
- `{room_type}`: Room category (2-lôžková, 3-lôžková, 4-lôžková)
- `{room_count}`: Number of rooms

### Pricing
- `{price}`: Price per night
- `{total_price}`: Total price for stay
- `{price_Xn}`: Price for X nights package
- `{discount_percentage}`: Discount amount (%)
- `{final_price}`: Price after discount

### Additional
- `{special_requests}`: Guest special requests
- `{amenities}`: Selected or included amenities
- `{additional_info}`: Context-specific information
- `{availability_hours}`: Hotel availability hours
- `{contact_phone}`: Hotel phone number
- `{contact_email}`: Hotel email address

---

## ERROR HANDLING TEMPLATES

### Missing Information
```
Dobrý deň,

Ďakujem za Váš dopyt.

Pre presnejšiu odpoveď potrebujeme ešte tieto informácie:
* {missing_info_1}
* {missing_info_2}

S pozdravom,

Hotel Sova
```

### System Unavailable
```
Dobrý deň,

Momentálne spracovávame Váš dopyt. Odpovieme Vám čo najskôr.

Ak je to naliehavé, môžete nás kontaktovať na +421 905 926 601.

S pozdravom,

Hotel Sova
```

### Out of Scope (Complex Query)
```
Dobrý deň,

Ďakujem za Váš dopyt.

Pre tento typ požiadavky Vás poprosíme kontaktovať nás telefonicky na +421 905 926 601, aby sme mohli vyriešiť všetky detaily.

S pozdravom,

Hotel Sova
```

---

## TESTING CHECKLIST

Before deploying templates, test:
- [ ] All variable substitutions work correctly
- [ ] Date formatting is consistent (DD.MM.YYYY)
- [ ] Currency formatting is correct (EUR with space)
- [ ] Language detection accuracy is >95%
- [ ] All diacritical marks display correctly (á, č, ď, é, í, ĺ, ň, ó, ŕ, š, ť, ú, ý, ž)
- [ ] Multi-line formatting renders properly in email clients
- [ ] Phone numbers are clickable
- [ ] Signature appears consistently

---

## VERSION HISTORY

**v1.0 - February 17, 2026**
- Initial template creation based on 288 email analysis
- Slovak, English, German, Hungarian, Polish templates
- Core automation categories covered
- Conditional logic defined

---

**Templates Created By:** Claude (Anthropic)  
**For:** Hotel Sova Automated Response System  
**Contact:** David Kálmán, Managing Director
