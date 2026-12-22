import json, sys
from datetime import date, timedelta
from pathlib import Path
import joblib, numpy as np, pandas as pd, shap
ROOT = Path('/home/claude/hcrm_demo'); sys.path.insert(0, str(ROOT/'src'))
import hotel_features as hf
bundle = joblib.load(ROOT/'models/hotel_cancel_model.joblib'); meta = json.load(open(ROOT/'models/model_metadata.json'))
ex = shap.TreeExplainer(bundle['pipeline'].named_steps['model'])
FR = {"lead_time": "Lead time (days booked in advance)", "deposit_type": "Deposit type", "country": "Guest country",
    "market_segment": "Market segment", "total_of_special_requests": "Special requests",
    "previous_cancellations": "Previous cancellations", "prev_cancel_rate": "Share of past bookings cancelled",
    "adr": "Price per night", "adr_per_person": "Price per guest per night", "customer_type": "Customer type",
    "distribution_channel": "Booking channel", "has_agent": "Booked through a travel agent", "has_company": "Paid by a company",
    "hotel": "Hotel", "total_nights": "Length of stay", "stays_in_weekend_nights": "Weekend nights",
    "month_sin": "Arrival month (season)", "month_cos": "Arrival month (season)", "arrival_weekday": "Arrival weekday",
    "is_repeated_guest": "Repeat guest", "previous_bookings_not_canceled": "Previous completed stays",
    "total_guests": "Number of guests", "adults": "Adults", "has_children": "Travelling with children",
    "reserved_room_type": "Room type", "meal": "Meal plan", "days_in_waiting_list": "Days on waiting list", "is_weekend_stay": "Includes a weekend"}
def orig(c):
    for k in hf.FEATURE_SETS['engineered']['categorical']:
        if c.startswith(k+'_'): return k
    return c
def explain(fr):
    X = bundle['pipeline'][:-1].transform(fr); sv = ex.shap_values(X, check_additivity=False)
    sv = sv[:, :, 1] if np.ndim(sv) == 3 else sv[1]
    s = pd.Series(sv[0], index=X.columns).groupby(orig).sum(); s = s.groupby(lambda c: FR.get(c, c)).sum()
    return s.sort_values(key=abs, ascending=False)
bd = date(2026,12,22); ar = bd + timedelta(days=60)
base = dict(hotel='City Hotel', lead_time=60, arrival_date_year=ar.year, arrival_date_month=ar.strftime('%B'),
    arrival_date_week_number=int(ar.isocalendar()[1]), arrival_date_day_of_month=ar.day, stays_in_weekend_nights=1, stays_in_week_nights=2,
    adults=2, children=0, babies=0, meal='BB', country='PRT', market_segment='Online TA', distribution_channel='TA/TO', is_repeated_guest=0,
    previous_cancellations=0, previous_bookings_not_canceled=0, reserved_room_type='A', deposit_type='No Deposit', agent=1, company=None,
    days_in_waiting_list=0, customer_type='Transient', adr=110.0, total_of_special_requests=0)
out = {}
for name, rec in [('A', base), ('B', {**base, 'is_repeated_guest': 1, 'total_of_special_requests': 3, 'previous_bookings_not_canceled': 2})]:
    fr = hf.record_to_frame(rec); r = float(hf.predict_risk(bundle, fr)[0]); c = explain(fr).head(8)
    out[name] = {'risk': r, 'shap': [[k, round(float(v), 4)] for k, v in c.items()]}
d = pd.read_csv(ROOT/'data/sample/sample_bookings.csv', keep_default_na=False, na_values=['', 'NA', 'NULL'])
rows = []
for i, row in d.iterrows():
    rec = {c: (None if pd.isna(row[c]) else row[c]) for c in hf.MODEL_INPUT_COLUMNS}
    errs, _ = hf.validate_booking(rec, {**meta['known_categories'], 'country': meta['frequent_countries']})
    risk = None if errs else float(hf.predict_risk(bundle, hf.record_to_frame(rec))[0])
    rows.append(dict(i=i, hotel=row['hotel'], lead=int(row['lead_time']), segment=row['market_segment'], deposit=row['deposit_type'],
                     country=row['country'] if isinstance(row['country'], str) else '—', adr=float(row['adr']) if not pd.isna(row['adr']) else None,
                     risk=risk, status=('invalid' if errs else ('HIGH' if risk >= meta['threshold'] else 'low')), issue=(errs[0] if errs else '')))
rows.sort(key=lambda r: (-1 if r['risk'] is None else r['risk']), reverse=True)
out['batch'] = rows
out['meta'] = {k: meta[k] for k in ['threshold', 'base_rate_train', 'train_rows', 'model']}
out['meta']['metrics'] = meta['metrics']; out['meta']['leak'] = meta['excluded_leakage_columns']
json.dump(out, open(ROOT/'brag-output/work/comp/data.json', 'w'), indent=1, default=str)
print(out['A']['risk'], out['A']['shap']); print(out['B']['risk'], out['B']['shap'])
for r in rows: print(r['status'], r['risk'], r['hotel'], r['lead'], r['segment'], r['deposit'], r['country'], r['adr'], r['issue'][:60])
print(out['meta']['base_rate_train'], out['meta']['train_rows'], out['meta']['metrics']['test'])
