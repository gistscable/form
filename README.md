# form

A faithful clone of the SurveyHeart form at
<https://surveyheart.com/form/6b047498ffacbb004589b7f4> ("ESCORTS SERVICE TEAM").

Rebuilt field-for-field from browser-saved copies of the live page
(welcome screen + form page), using the page's own images and icons.

## What's in it

- `index.html` — the full SurveyHeart classic responder page:
  - **Welcome screen** — "ESCORTS SERVICE TEAM" / "APPOINTMENT BOOKING" with a
    white bordered **Start** button, plus the fixed `EN` language selector
    (Arabic, French, Hindi, Indonesian, Kannada, Malayalam, Marathi, Persian,
    Portuguese (Brazil), Punjabi (Gurmukhi), Spanish, Tamil, Telugu)
  - **Form page** — centred header (form title + APPOINTMENT BOOKING), then the
    8 required question cards, exactly as served (same ids, square corners,
    grey "Required" chips, 0/100 counters):
    1. NAME — short text
    2. PHONE NUMBER OR EMAIL — short text
    3. CLIENT'S ADDRESS — short text
    4. AGE — short text
    5. MODE OF VISIT — radio: INCALL / OUTCALL
    6. SERVICE NEEDED — radio: ESCORT / DELIVERY / MASSAGE
    7. BOOKING FEE — radio: 100-200 / 300-400 / 500-600 / 700-800
    8. PAYMENT METHOD — radio: E-TRANSFER / GIFT CARD / PAYPAL / BITCOIN
  - **Clear form** (white) and **Submit ✓** (black) buttons, the
    "This form content is not created or endorsed by SurveyHeart - Report Abuse"
    disclaimer (SurveyHeart opens the About popup), scroll FAB, fixed bottom
    bar with the live "Answered n of 8" chip (and the ✓ submit icon on mobile)
  - **After submission only** — the whole success section below the form
    (Submitted card + booking summary) is hidden until a valid submit:
    spinner → green tick, "Submitted / Thanks for completing this form!",
    Share pill, Add Response button, the
    "Create a form like this with SurveyHeart — INSTALL" byline, and an
    **Appointment Booking** summary card listing the answers just submitted
    (name, phone/email, address, age, mode of visit, service needed,
    booking fee, payment method). The Yoga article that SurveyHeart serves
    below this form has been removed entirely, per the form owner's request.
  - **Share Form Link** modal — link field, blue Copy Link button, and the
    FaceBook / WhatsApp / GMail / LinkedIn / X icons, using the original SVGs
- `assets/` — the form's own files taken from the saved page: SurveyHeart logo
  (About popup), Google Play badge, and the exact share/done/expand/close/copy icons.

## Behaviour

- Start swaps the welcome screen for the form, Stop/Submit validates all 8
  required questions (snackbar + scroll to the first missing one), the
  Answered counter updates live, Clear form resets everything, and Add
  Response brings a blank form back — same flow as the live page.
- Submissions are validated and shown locally; nothing is sent to a server.

## Run it (with the Telegram backend)

The page and backend are served together by `server.py`
(Python 3.9+, standard library only — nothing to install):

```sh
cp .env.example .env   # then fill in your Telegram values (see below)
python3 server.py      # listens on PORT, default 8001
```

then open <http://localhost:8001/>.

### Sending submissions to Telegram

1. In Telegram, message **@BotFather** → `/newbot` → copy the bot token it
   gives you (`TELEGRAM_BOT_TOKEN`, looks like `123456789:AA…`).
2. Start a chat with your new bot and send it anything (e.g. `/start`).
3. Open `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` in a browser
   and copy the `"id"` value inside `"chat"` — that's `TELEGRAM_CHAT_ID`.
   To send to a group instead: add the bot to the group, send a message
   there, and use that group's id from `getUpdates` (it's a negative
   number). Several recipients can be comma-separated:
   `TELEGRAM_CHAT_ID=123456789,-1001234567890`.
4. Put both values in `.env` (already git-ignored — never commit it) **or**
   set them as environment variables on your host (Render/Railway/your VPS).
5. Restart: `python3 server.py`. Check `GET /api/health` → `"telegramConfigured": true`.

Every completed form is POSTed to `POST /api/submit`; the server validates
all 8 required answers, formats them (HTML-escaped) and sends one Telegram
message per recipient:

```
New Appointment Booking
ESCORTS SERVICE TEAM

NAME: …
PHONE NUMBER OR EMAIL: …
CLIENT'S ADDRESS: …
AGE: …
MODE OF VISIT: …
SERVICE NEEDED: …
BOOKING FEE: …
PAYMENT METHOD: …
```

Every submission is also appended to `submissions.jsonl` on the server as a
backup log (git-ignored). If Telegram delivery fails, the visitor gets an
error and their filled form is restored — nothing is silently lost.

> Note: until the two Telegram variables are set, `/api/submit` answers
> `503` ("not configured") and the page shows that message instead of the
> Submitted tick, so you can tell at a glance that setup is incomplete.
