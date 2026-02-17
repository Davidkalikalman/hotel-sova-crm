# Hotel Sova AI Draft Service

Generates reply drafts for incoming guest emails using Claude API.
A human reviews and sends each draft — nothing is auto-sent.

## How it works

```
New email → IMAP sync (every 5 min) → Krayin creates lead
→ Workflow "AI Draft on New Lead" fires webhook
→ POST http://ai-service:5000/draft  { "lead_id": 123 }
→ Claude reads hotel_data.yaml (prices, availability)
→ Draft saved as note on the lead
→ Staff opens lead → copies note → sends reply
```

## Setup (one-time)

### 1. Add your Anthropic API key

Edit `krayin-hotel-crm/.env`:
```
ANTHROPIC_API_KEY=sk-ant-...your-key-here...
```

Get a key at: https://console.anthropic.com/

Then restart the AI container:
```bash
docker compose restart ai-service
```

### 2. That's it. The workflow is already configured in Krayin.

---

## Update pricing / availability

Edit `ai-service/hotel_data.yaml` — changes take effect immediately
(no restart needed, the file is re-read on every webhook call).

Key fields to keep current:
- `rooms.*/available: true/false` — mark room as sold out
- `rooms.*/price_per_night` — update nightly rate
- `packages.*` — update multi-night bundle prices
- `blocked_periods` — add fully booked date ranges
- `special_notes` — seasonal notes, minimum stays, promotions

### Verify YAML is valid after editing:
```bash
docker compose exec krayin curl -s -X POST http://ai-service:5000/reload
```

---

## Viewing drafts in Krayin

1. Open http://localhost:8080/admin/leads
2. Click any lead
3. Scroll down to **Activities** tab
4. Look for note titled "🤖 AI Draft – review before sending"
5. Copy the text → click Reply on the email → paste → edit if needed → Send

---

## Troubleshooting

### Check ai-service logs:
```bash
docker compose logs ai-service --tail=50
```

### Test manually:
```bash
# From inside krayin container:
docker compose exec krayin php -r "
\$ch = curl_init('http://ai-service:5000/draft');
curl_setopt(\$ch, CURLOPT_POST, 1);
curl_setopt(\$ch, CURLOPT_POSTFIELDS, json_encode(['lead_id' => 1]));
curl_setopt(\$ch, CURLOPT_HTTPHEADER, ['Content-Type: application/json']);
curl_setopt(\$ch, CURLOPT_RETURNTRANSFER, true);
echo curl_exec(\$ch);
"
```

### Health check:
```bash
docker compose exec krayin curl http://ai-service:5000/health
```
