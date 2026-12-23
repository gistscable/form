# form

A faithful clone of the SurveyHeart form at
<https://surveyheart.com/form/6b047498ffacbb004589b7f4> ("ESCORTS SERVICE TEAM").

## What's in it

- `index.html` — the full SurveyHeart classic responder page:
  - loader animation, theme background image, welcome screen with **START** button
  - fixed top navigation (SurveyHeart logo + form title + share button)
  - the article card exactly as served: hero image, heading
    "Yoga in India 2026: How to Start, What It Costs, and Which Style Fits You",
    date "24 June 2026, 11:20 AM", all paragraphs with their bold pricing
    highlights, and the closing blockquote
  - **Submit** button → "Submitted" thank-you screen with the animated check,
    add-response button and the SurveyHeart install promo
  - share dialog (Copy Link, FaceBook, WhatsApp, GMail, LinkedIn, Twitter),
    "not created or endorsed by SurveyHeart - Report Abuse" disclaimer,
    scroll FAB and toast notifications
- `assets/hero-fallback.jpg` — local copy of the hero/yoga image, used only if
  the original SurveyHeart CDN image (`surveyheartmedia.s3.../themes/sh_1782220736119.jpg`)
  can't be reached; the page hotlinks the original image first so it matches
  the live form pixel-for-pixel.

## Run it

Any static server works, e.g.:

```sh
python3 -m http.server 8000 --bind 0.0.0.0
```

then open <http://localhost:8000/>.

## Note

SurveyHeart renders any fill-in questions from in-page data after the START
button, so they are not part of the page's readable text. This clone
reproduces everything the linked page serves as content (welcome screen,
article card, submit/thank-you flow, share and disclaimer chrome). If the
live form shows extra questions after START, send a screenshot of them and
they can be added field-for-field.
