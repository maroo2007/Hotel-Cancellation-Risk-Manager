"""Reload the saved model in a fresh Python process and score a few example bookings.

Run from the project root:   python src/predict.py
Shows that the saved bundle works on its own, validates input and survives missing values / unknown categories.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import joblib  # noqa: E402
import hotel_features as hf  # noqa: E402

bundle = joblib.load(ROOT / "models" / "hotel_cancel_model.joblib")
meta = json.load(open(ROOT / "models" / "model_metadata.json"))
assert meta["input_columns"] == hf.MODEL_INPUT_COLUMNS, "app/model schema mismatch"
known = dict(meta["known_categories"])
known["country"] = meta["frequent_countries"]

base = dict(hotel="City Hotel", lead_time=200, arrival_date_year=2026, arrival_date_month="August",
            arrival_date_week_number=32, arrival_date_day_of_month=10, stays_in_weekend_nights=1,
            stays_in_week_nights=3, adults=2, children=0, babies=0, meal="BB", country="PRT",
            market_segment="Online TA", distribution_channel="TA/TO", is_repeated_guest=0,
            previous_cancellations=0, previous_bookings_not_canceled=0, reserved_room_type="A",
            deposit_type="No Deposit", agent=9, company=None, days_in_waiting_list=0,
            customer_type="Transient", adr=140.0, total_of_special_requests=0)
samples = {
    "long lead time, online agency, no requests": base,
    "last-minute direct booking with 2 requests": {**base, "lead_time": 3, "market_segment": "Direct", "distribution_channel": "Direct",
                                                   "agent": None, "total_of_special_requests": 2, "country": "GBR"},
    "unseen country code (XYZ)": {**base, "country": "XYZ"},
    "INVALID: no guests and negative price": {**base, "adults": 0, "adr": -5},
}
print(f"loaded: {meta['model']} | threshold {meta['threshold']:.3f} | scikit-learn {meta['versions']['scikit-learn']}")
for name, rec in samples.items():
    errors, warnings = hf.validate_booking(rec, known)
    if errors:
        print(f"- {name}: REJECTED -> {errors}")
        continue
    risk = float(hf.predict_risk(bundle, hf.record_to_frame(rec))[0])
    label = "HIGH" if risk >= meta["threshold"] else "low"
    print(f"- {name}: risk {risk:.2f} ({label})" + (f" | warnings: {warnings}" if warnings else ""))
print("inference OK")
