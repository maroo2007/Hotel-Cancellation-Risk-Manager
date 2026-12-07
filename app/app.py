"""Hotel Cancellation Risk Manager — Streamlit app.

Run from the project root:   streamlit run app/app.py
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import hotel_features as hf  # noqa: E402

st.set_page_config(page_title="Hotel Cancellation Risk Manager", page_icon="🏨", layout="wide")

FRIENDLY = {  # plain-language names for the explanation
    "lead_time": "Lead time (days booked in advance)", "deposit_type": "Deposit type", "country": "Guest country",
    "market_segment": "Market segment", "total_of_special_requests": "Special requests",
    "previous_cancellations": "Previous cancellations", "prev_cancel_rate": "Share of past bookings cancelled",
    "adr": "Price per night", "adr_per_person": "Price per guest per night", "customer_type": "Customer type",
    "distribution_channel": "Booking channel", "has_agent": "Booked through a travel agent", "has_company": "Paid by a company",
    "hotel": "Hotel", "total_nights": "Length of stay", "stays_in_weekend_nights": "Weekend nights",
    "month_sin": "Arrival month (season)", "month_cos": "Arrival month (season)", "arrival_weekday": "Arrival weekday",
    "is_repeated_guest": "Repeat guest", "previous_bookings_not_canceled": "Previous completed stays",
    "total_guests": "Number of guests", "adults": "Adults", "has_children": "Travelling with children",
    "reserved_room_type": "Room type", "meal": "Meal plan", "days_in_waiting_list": "Days on waiting list",
    "is_weekend_stay": "Includes a weekend",
}
FORM_LABELS = {**FRIENDLY, "adr": "Price per night (€)", "stays_in_week_nights": "Week nights", "children": "Children",
               "babies": "Babies", "arrival_date_month": "Arrival month"}


def friendly_msg(msg):
    """Replace raw column names like 'adr' with the label the user sees in the form."""
    for col, label in FORM_LABELS.items():
        msg = msg.replace(f"'{col}'", f"**{label}**")
    return msg


MEALS = {"BB": "Bed & Breakfast", "HB": "Half board", "FB": "Full board", "SC": "No meal"}


@st.cache_resource
def load_model():
    bundle = joblib.load(ROOT / "models" / "hotel_cancel_model.joblib")
    meta = json.load(open(ROOT / "models" / "model_metadata.json"))
    import shap
    explainer = shap.TreeExplainer(bundle["pipeline"].named_steps["model"])
    return bundle, meta, explainer


try:
    bundle, meta, explainer = load_model()
except Exception as exc:  # e.g. missing file or a different scikit-learn version
    st.error("The saved model could not be loaded. Run `python src/train_final_model.py` from the project root "
             f"to rebuild it with your installed library versions.\n\nDetails: {exc}")
    st.stop()

SCHEMA_OK = meta["input_columns"] == hf.MODEL_INPUT_COLUMNS
KNOWN = dict(meta["known_categories"])
KNOWN_FOR_WARNINGS = {**KNOWN, "country": meta["frequent_countries"]}
SCORE_WORD = "probability" if meta.get("score_is_calibrated_probability") else "risk score"


def original_feature(col: str) -> str:
    for c in hf.FEATURE_SETS["engineered"]["categorical"]:
        if col.startswith(c + "_"):
            return c
    return col


def explain(frame: pd.DataFrame) -> pd.Series:
    """SHAP contributions of one booking, one-hot columns summed back to the original feature."""
    X = bundle["pipeline"][:-1].transform(frame)
    sv = explainer.shap_values(X, check_additivity=False)
    sv = sv[:, :, 1] if np.ndim(sv) == 3 else sv[1]
    s = pd.Series(sv[0], index=X.columns).groupby(original_feature).sum()
    s = s.groupby(lambda c: FRIENDLY.get(c, c)).sum()
    return s.sort_values(key=abs, ascending=False)


# ------------------------------------------------------------------ sidebar
st.sidebar.header("Settings")
threshold = st.sidebar.slider("Alert threshold", 0.05, 0.95, float(round(meta["threshold"], 2)), 0.01,
                              help="Bookings at or above this value are flagged as high risk. "
                                   f"Default {meta['threshold']:.2f} = best F1 on training data.")
st.sidebar.caption(f"Model: **{meta['model']}** · test ROC-AUC **{meta['metrics']['test']['ROC-AUC']:.3f}** · "
                   f"recall **{meta['metrics']['test']['Recall']:.2f}** · precision **{meta['metrics']['test']['Precision']:.2f}**")
st.sidebar.caption("✅ App uses the same input schema as the trained pipeline" if SCHEMA_OK else "⚠️ Schema mismatch")

st.title("🏨 Hotel Cancellation Risk Manager")
st.write("Estimate how likely a **new booking is to be cancelled**, see **why**, and decide whether to follow up. "
         "Decision support only: the hotel staff decides what to do.")

tab1, tab2, tab3 = st.tabs(["Single booking", "Batch (CSV upload)", "About the model"])

# ------------------------------------------------------------------ single booking
with tab1:
    with st.form("booking"):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.subheader("Stay")
            hotel = st.selectbox("Hotel", KNOWN["hotel"])
            booking_day = st.date_input("Booking date", value=date.today())
            arrival = st.date_input("Arrival date", value=date.today() + timedelta(days=60))
            wk_end = st.number_input("Weekend nights", 0, 20, 1)
            wk = st.number_input("Week nights", 0, 50, 2)
            room = st.selectbox("Reserved room type", KNOWN["reserved_room_type"])
            meal = st.selectbox("Meal plan", [m for m in ["BB", "HB", "FB", "SC"] if m in KNOWN["meal"]], format_func=lambda m: f"{m} – {MEALS[m]}")
        with c2:
            st.subheader("Guests")
            adults = st.number_input("Adults", 0, 6, 2)
            children = st.number_input("Children", 0, 5, 0)
            babies = st.number_input("Babies", 0, 5, 0)
            countries = ["(unknown)"] + KNOWN["country"]
            country = st.selectbox("Guest country (ISO-3)", countries, index=countries.index("PRT") if "PRT" in countries else 0)
            customer = st.selectbox("Customer type", KNOWN["customer_type"], index=KNOWN["customer_type"].index("Transient") if "Transient" in KNOWN["customer_type"] else 0)
            repeated = st.checkbox("Repeat guest")
            prev_c = st.number_input("Previous cancellations", 0, 30, 0)
            prev_ok = st.number_input("Previous completed stays", 0, 80, 0)
        with c3:
            st.subheader("Booking")
            segment = st.selectbox("Market segment", KNOWN["market_segment"], index=KNOWN["market_segment"].index("Online TA") if "Online TA" in KNOWN["market_segment"] else 0)
            channel = st.selectbox("Distribution channel", KNOWN["distribution_channel"], index=KNOWN["distribution_channel"].index("TA/TO") if "TA/TO" in KNOWN["distribution_channel"] else 0)
            deposit = st.selectbox("Deposit type", KNOWN["deposit_type"], index=KNOWN["deposit_type"].index("No Deposit") if "No Deposit" in KNOWN["deposit_type"] else 0)
            via_agent = st.checkbox("Booked through a travel agent", value=True)
            via_company = st.checkbox("Paid by a company")
            adr = st.number_input("Price per night (€)", min_value=-100.0, max_value=5000.0, value=110.0, step=5.0)
            requests = st.number_input("Special requests", 0, 5, 0)
            waiting = st.number_input("Days on waiting list", 0, 400, 0)
        submitted = st.form_submit_button("Estimate cancellation risk", type="primary")

    if submitted:
        lead_time = (arrival - booking_day).days
        record = dict(hotel=hotel, lead_time=lead_time, arrival_date_year=arrival.year, arrival_date_month=arrival.strftime("%B"),
                      arrival_date_week_number=int(arrival.isocalendar()[1]), arrival_date_day_of_month=arrival.day,
                      stays_in_weekend_nights=wk_end, stays_in_week_nights=wk, adults=adults, children=children, babies=babies,
                      meal=meal, country=None if country == "(unknown)" else country, market_segment=segment,
                      distribution_channel=channel, is_repeated_guest=int(repeated), previous_cancellations=prev_c,
                      previous_bookings_not_canceled=prev_ok, reserved_room_type=room, deposit_type=deposit,
                      agent=1 if via_agent else None, company=1 if via_company else None, days_in_waiting_list=waiting,
                      customer_type=customer, adr=adr, total_of_special_requests=requests)
        errors, warnings = hf.validate_booking(record, KNOWN_FOR_WARNINGS)
        if record["country"] is None:
            errors = [e for e in errors if "'country'" not in e]
            warnings.append("Country unknown: treated as 'Missing', as in training.")
        if lead_time < 0:
            errors.append("The arrival date must be on or after the booking date.")
        if errors:
            st.error("Please fix the following before estimating the risk:\n\n" + "\n".join(f"- {friendly_msg(e)}" for e in errors))
        else:
            for w in warnings:
                st.warning(friendly_msg(w))
            frame = hf.record_to_frame(record)
            risk = float(hf.predict_risk(bundle, frame)[0])
            high = risk >= threshold
            a, b = st.columns([1, 2])
            with a:
                st.metric(f"Cancellation {SCORE_WORD}", f"{risk:.0%}")
                st.progress(min(max(risk, 0.0), 1.0))
                if high:
                    st.error(f"**HIGH RISK** (≥ {threshold:.2f}). Suggested action: confirm the booking with the guest, "
                             "send a reminder, or consider a deposit / overbooking buffer.")
                else:
                    st.success(f"**Low risk** (< {threshold:.2f}). No special action needed.")
                st.caption(f"Lead time: {lead_time} days · average cancellation rate in training: {meta['base_rate_train']:.0%}")
            with b:
                contrib = explain(frame)
                top = contrib.head(8)[::-1]
                fig, ax = plt.subplots(figsize=(7, 3.6))
                ax.barh(top.index, top.values, color=["#E8574C" if v > 0 else "#4C9BE8" for v in top.values])
                ax.axvline(0, color="k", lw=0.8)
                ax.set_xlabel("effect on the model score (red = raises risk, blue = lowers risk)")
                ax.set_title("Why this result? (SHAP)")
                plt.tight_layout()
                st.pyplot(fig)
                st.markdown("**In plain words:**")
                for name, v in contrib.head(4).items():
                    st.write(f"- **{name}** {'raises' if v > 0 else 'lowers'} the risk ({v:+.2f}).")

# ------------------------------------------------------------------ batch
with tab2:
    st.write("Upload a CSV with these columns (one booking per row). Rows that fail validation are reported, not scored.")
    st.code(", ".join(hf.MODEL_INPUT_COLUMNS), language=None)
    st.caption("Try it with the example file `data/sample/sample_bookings.csv` (20 real test bookings + 2 deliberately invalid rows).")
    up = st.file_uploader("CSV file", type="csv")
    if up is not None:
        try:
            data = pd.read_csv(up, keep_default_na=False, na_values=["", "NA", "NULL"])
        except Exception as exc:
            st.error(f"Could not read the file as CSV: {exc}")
            st.stop()
        missing = [c for c in hf.MODEL_INPUT_COLUMNS if c not in data.columns]
        if missing:
            st.error(f"Missing required columns: {missing}")
        else:
            data = data.reset_index(drop=True)
            status, issues, valid_frames = [], [], []
            for i, row in data.iterrows():            # 1) validate every row
                rec = {c: (None if pd.isna(row[c]) else row[c]) for c in hf.MODEL_INPUT_COLUMNS}
                errs, warns = hf.validate_booking(rec, KNOWN_FOR_WARNINGS)
                status.append("invalid" if errs else "ok")
                issues.append("; ".join(errs or warns))
                if not errs:
                    valid_frames.append(hf.record_to_frame(rec).set_axis([i]))
            risk = pd.Series(np.nan, index=data.index)
            if valid_frames:                           # 2) score all valid rows in one call (fast)
                valid = pd.concat(valid_frames)
                risk.loc[valid.index] = hf.predict_risk(bundle, valid).round(3)
            out = data.assign(risk=risk, status=[("HIGH" if r >= threshold else "low") if s == "ok" else s for s, r in zip(status, risk)],
                              issues=issues).sort_values("risk", ascending=False)
            st.write(f"{(out.status == 'HIGH').sum()} high-risk · {(out.status == 'low').sum()} low-risk · {(out.status == 'invalid').sum()} invalid rows")
            st.dataframe(out, use_container_width=True)
            st.download_button("Download results", out.to_csv(index=False).encode(), "risk_scores.csv", "text/csv")

# ------------------------------------------------------------------ about
with tab3:
    m = meta["metrics"]
    st.subheader("Model")
    st.write(f"**{meta['model']}** with parameters `{meta['params']}`, trained on {meta['train_rows']:,} bookings "
             "(two Portuguese hotels, 2015–2017; dataset: Antonio, Almeida & Nunes 2019, CC BY 4.0).")
    st.write(f"Cross-validated ROC-AUC {m['cv_roc_auc_mean']:.3f} ± {m['cv_roc_auc_std']:.3f}; untouched test set ROC-AUC "
             f"{m['test']['ROC-AUC']:.3f} (95% CI {m['test_roc_auc_95ci'][0]:.3f}–{m['test_roc_auc_95ci'][1]:.3f}); "
             f"trained on 2015–16 and tested on 2017: ROC-AUC {m['time_shift_roc_auc_2017']:.3f}.")
    st.write(f"The score is calibrated with isotonic regression (test ECE {m['test_ece']:.3f}); it is shown as a "
             f"**{SCORE_WORD}**.")
    st.subheader("Not used (would leak the answer)")
    st.table(pd.DataFrame({"column": list(meta["excluded_leakage_columns"]), "reason": list(meta["excluded_leakage_columns"].values())}))
    st.subheader("Limitations")
    st.write("- Learned from two hotels in Portugal; other hotels may behave differently.\n"
             "- Cancellation rates rose every year in the data: monitor the model and retrain regularly.\n"
             "- 'Non Refund' deposits were cancelled very often in this data (mostly group/agency blocks); this reflects "
             "the hotels' past process, not a rule that deposits cause cancellations.\n"
             "- Country may be updated at check-in; treat its influence with care.\n"
             "- Decision support only. Never refuse or cancel a booking automatically based on this score.")
