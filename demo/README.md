# Demo

`app_demo.mp4` (72 s, 1920×1080, original soundtrack) walks through the app:

1. The problem: more than 1 in 4 bookings in the data was cancelled.
2. The model: trained on 69,784 bookings, tested once on 17,446 it never saw.
3. **Case A**: an online booking, 60 days ahead, no special requests → 60 % HIGH risk, with the SHAP reasons.
4. **Case B**: the same booking for a loyal guest (repeat guest, 3 requests, 2 past stays) → 6 % LOW risk.
5. **Invalid input** (0 adults, price −5 €) → a friendly error message, no crash.
6. **Batch CSV** (`data/sample/sample_bookings.csv`) → 2 high-risk · 18 low-risk · 2 invalid rows.
7. **Trust**: test metrics, the five leakage columns the model never sees, and "decision support only".

Every number on screen comes from the saved model (`models/hotel_cancel_model.joblib`) and the real app.
The risk of Case A depends on today's date, because the form uses today as the booking date: it showed 60 % when the video was made (booking 22 Dec 2026, arrival 20 Feb 2027).

## How it was made (`scripts/`, for reference only)
- `capture.py` runs the real Streamlit app in a headless browser and captures every state at 2× resolution.
- `data_export.py` computes the real risks, SHAP values and batch scores shown in the animated parts.
- `prep.py` cuts the captured screens into layers; `comp/index.html` + `comp/comp.js` draw each frame as a function of time.
- `render.py` renders the 2,160 frames; `music.py` composes the soundtrack (100 BPM, every cut on the beat).

The paths inside the scripts point to the author's working folder and must be edited before re-running.
