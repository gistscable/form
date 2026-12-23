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
  - **Submitted card** after a valid submit — spinner → green tick,
    "Submitted / Thanks for completing this form!", Share pill,
    Add Response button, and the "Create a form like this with SurveyHeart — INSTALL" byline
  - **Article section** below the form, exactly as served: heading
    "Yoga in India 2026: How to Start, What It Costs, and Which Style Fits You",
    the original hero photo (`assets/sh_1782220736119.jpg`), blue-dot byline
    "24 June 2026, 11:20 AM" with Copy/Share pills, all paragraphs with their
    bold pricing highlights, and the closing blockquote
  - **Share Form Link** modal — link field, blue Copy Link button, and the
    FaceBook / WhatsApp / GMail / LinkedIn / X icons, using the original SVGs
- `assets/` — the form's own files taken from the saved page: hero photo,
  SurveyHeart logo (About popup), Google Play badge, and the exact
  share/done/expand/close/copy icons.

## Behaviour

- Start swaps the welcome screen for the form, Stop/Submit validates all 8
  required questions (snackbar + scroll to the first missing one), the
  Answered counter updates live, Clear form resets everything, and Add
  Response brings a blank form back — same flow as the live page.
- Submissions are validated and shown locally; nothing is sent to a server.

## Run it

Any static server works, e.g.:

```sh
python3 -m http.server 8001 --bind 0.0.0.0
```

then open <http://localhost:8001/>.
