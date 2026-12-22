"""Hotel Cancellation Risk Manager — Streamlit app.

Run from the project root:   streamlit run app/app.py
"""
import base64
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import hotel_features as hf  # noqa: E402

st.set_page_config(page_title="Hotel Cancellation Risk Manager", page_icon="🏨", layout="wide")

# ------------------------------------------------------------------ vintage hotel theme
CREAM, PARCH, BURG, GOLD, FOREST, INK = "#F5EDDC", "#EADFC5", "#6B1E2A", "#B8923A", "#2F4A3A", "#2B1D14"
st.markdown(f"""
<style>
@font-face {{ font-family: 'Playfair Display'; src: url('app/static/fonts/PlayfairDisplay.woff2') format('woff2'); font-weight: 400 900; font-display: swap; }}
@font-face {{ font-family: 'Cormorant Garamond'; src: url('app/static/fonts/CormorantGaramond.woff2') format('woff2'); font-weight: 300 700; font-display: swap; }}
@font-face {{ font-family: 'Cormorant Garamond'; font-style: italic; src: url('app/static/fonts/CormorantGaramond-Italic.woff2') format('woff2'); font-weight: 300 700; font-display: swap; }}
html, body, .stApp, [data-testid="stMarkdownContainer"], label, p, li, td, th {{
    font-family: 'Cormorant Garamond', Georgia, 'Times New Roman', serif; color: {INK}; }}
.stApp {{ background: {CREAM}; font-size: 1.12rem; }}
[data-testid="stHeader"] {{ background: transparent; }}
h1, h2, h3, h4 {{ font-family: 'Playfair Display', Georgia, serif !important; color: {BURG} !important; letter-spacing: .02em; }}
h3 {{ border-bottom: 1px solid {GOLD}; padding-bottom: .25rem; }}
[data-testid="stSidebar"] {{ background: {BURG}; border-right: 4px double {GOLD}; }}
[data-testid="stSidebar"] * {{ color: {CREAM} !important; }}
[data-testid="stSidebar"] h2 {{ font-family: 'Playfair Display', serif; color: {GOLD} !important; }}
[data-testid="stSidebar"] [data-testid="stSlider"] [role="group"] > div > div[data-rac]:not([data-orientation]) {{ background: {GOLD} !important; border: 2px solid {CREAM} !important; width: 16px !important; height: 16px !important; }}
[data-testid="stSidebar"] [data-testid="stSlider"] [role="group"] > div > div:first-child {{ background: {GOLD} !important; }}
[data-testid="stSidebar"] [data-baseweb="slider"] div[role="slider"] {{ background: {GOLD} !important; border: 2px solid {CREAM} !important; }}
[data-testid="stSidebar"] [data-baseweb="slider"] > div > div {{ background: rgba(245,237,220,.35) !important; }}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {{ color: {CREAM} !important; opacity: 1 !important; }}
[data-testid="stSidebar"] [data-testid="stSliderThumbValue"] {{ color: {GOLD} !important; }}
.hero {{ text-align: center; padding: 1.6rem 1rem 1.2rem; margin-bottom: 1rem; border: 1px solid {GOLD};
        outline: 1px solid {GOLD}; outline-offset: 5px; background: {PARCH}; }}
.hero .stars {{ color: {GOLD}; letter-spacing: .5em; font-size: .9rem; }}
.hero h1 {{ font-size: 2.5rem; margin: .2rem 0; color: {BURG} !important; }}
.hero .sub {{ font-style: italic; font-size: 1.15rem; color: {INK}; }}
.hero .rule {{ width: 140px; height: 1px; background: {GOLD}; margin: .7rem auto; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 1.5rem; border-bottom: 1px solid {GOLD}; }}
.stTabs [data-baseweb="tab"] {{ font-family: 'Playfair Display', serif; font-size: 1.05rem; color: {INK}; }}
.stTabs [aria-selected="true"] {{ color: {BURG} !important; }}
.stTabs [data-baseweb="tab-highlight"] {{ background-color: {BURG} !important; }}
[data-testid="stForm"] {{ background: {PARCH}; border: 1px solid {GOLD}; border-radius: 2px; padding: 1.2rem; }}
.stFormSubmitButton > button, .stDownloadButton > button {{ background: {BURG}; color: {CREAM}; border: 1px solid {GOLD};
    border-radius: 2px; font-family: 'Playfair Display', serif; letter-spacing: .08em; text-transform: uppercase; padding: .55rem 1.6rem; }}
.stFormSubmitButton > button:hover, .stDownloadButton > button:hover {{ background: {GOLD}; color: {INK}; border-color: {BURG}; }}
.stFormSubmitButton > button p, .stDownloadButton > button p {{ color: {CREAM} !important; }}
.stFormSubmitButton > button:hover p, .stDownloadButton > button:hover p {{ color: {INK} !important; }}
[data-testid="stMetricValue"] {{ font-family: 'Playfair Display', serif; color: {BURG}; font-size: 3rem; }}
[data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"] {{ background: {CREAM} !important; border-radius: 2px !important; }}
.stProgress > div > div > div {{ background-color: {BURG} !important; }}
.keycard {{ border: 1px solid {GOLD}; outline: 1px solid {GOLD}; outline-offset: 4px; padding: .9rem 1.1rem; margin: .8rem 0; background: {CREAM}; }}
.keycard .tag {{ font-family: 'Playfair Display', serif; letter-spacing: .15em; text-transform: uppercase; font-weight: 700; }}
.keycard.high {{ border-left: 8px solid {BURG}; }} .keycard.high .tag {{ color: {BURG}; }}
.keycard.low  {{ border-left: 8px solid {FOREST}; }} .keycard.low .tag {{ color: {FOREST}; }}
.footer {{ text-align: center; color: {BURG}; font-style: italic; margin-top: 2rem; padding-top: .8rem; border-top: 1px solid {GOLD}; }}
</style>
""", unsafe_allow_html=True)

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
st.sidebar.header("Front desk settings")
threshold = st.sidebar.slider("Alert threshold", 0.05, 0.95, float(round(meta["threshold"], 2)), 0.01,
                              help="Bookings at or above this value are flagged as high risk. "
                                   f"Default {meta['threshold']:.2f} = best F1 on training data.")
st.sidebar.caption(f"Model: **{meta['model']}** · test ROC-AUC **{meta['metrics']['test']['ROC-AUC']:.3f}** · "
                   f"recall **{meta['metrics']['test']['Recall']:.2f}** · precision **{meta['metrics']['test']['Precision']:.2f}**")
st.sidebar.caption("✅ App uses the same input schema as the trained pipeline" if SCHEMA_OK else "⚠️ Schema mismatch")

st.markdown("""
<div class="hero">
  <div class="stars">★ ★ ★ ★ ★</div>
  <h1>Hotel Cancellation Risk Manager</h1>
  <div class="rule"></div>
  <div class="sub">The reservations desk's trusted concierge: how likely is a new booking to be cancelled, and why?</div>
  <div class="sub" style="font-size:.95rem;margin-top:.4rem">Decision support only: the hotel staff decides what to do.</div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["Single booking", "Batch (CSV upload)", "About the model", "Beat the AI"])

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
                    st.markdown(f'<div class="keycard high"><span class="tag">High risk</span> (≥ {threshold:.2f})<br>'
                                'Suggested action: confirm the booking with the guest, send a reminder, '
                                'or consider a deposit / overbooking buffer.</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="keycard low"><span class="tag">Low risk</span> (&lt; {threshold:.2f})<br>'
                                'No special action needed.</div>', unsafe_allow_html=True)
                st.caption(f"Lead time: {lead_time} days · average cancellation rate in training: {meta['base_rate_train']:.0%}")
            with b:
                contrib = explain(frame)
                top = contrib.head(8)[::-1]
                fig, ax = plt.subplots(figsize=(7, 3.6), facecolor=CREAM)
                ax.set_facecolor(CREAM)
                ax.barh(top.index, top.values, color=[BURG if v > 0 else FOREST for v in top.values])
                ax.axvline(0, color=INK, lw=0.8)
                for sp in ("top", "right"):
                    ax.spines[sp].set_visible(False)
                for sp in ("left", "bottom"):
                    ax.spines[sp].set_color(GOLD)
                ax.set_xlabel("effect on the model score (burgundy = raises risk, green = lowers risk)")
                ax.set_title("Why this result? (SHAP)", fontfamily="serif", color=BURG)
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

# ------------------------------------------------------------------ game
@st.cache_data
def game_page(threshold_value: float) -> str | None:
    """The 'Beat the AI' game as one self-contained HTML page: fonts and bookings are inlined, so it works offline."""
    pool_path = ROOT / "data" / "game" / "game_pool.json"
    if not pool_path.exists():
        return None
    fonts = ROOT / "app" / "static" / "fonts"
    def face(family, file, style="normal", weight="400 900"):
        data = base64.b64encode((fonts / file).read_bytes()).decode()
        return (f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};"
                f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    css = "\n".join([face("Playfair Display", "PlayfairDisplay.woff2"),
                     face("Cormorant Garamond", "CormorantGaramond.woff2", weight="300 700"),
                     face("Cormorant Garamond", "CormorantGaramond-Italic.woff2", "italic", "300 700")])
    page = (ROOT / "app" / "game" / "game.html").read_text(encoding="utf-8")
    return (page.replace("/*__FONTS__*/", css)
                .replace("/*__DATA__*/null", pool_path.read_text(encoding="utf-8"))
                .replace("/*__THRESHOLD__*/0.357", f"{threshold_value:.4f}"))


with tab4:
    page = game_page(float(threshold))
    if page is None:
        st.warning("The game's bookings are missing. Build them once with `python src/make_game_pool.py` (about 10 minutes).")
    else:
        if hasattr(st, "iframe"):  # newer Streamlit: sizes itself to the game screen
            st.iframe(page, height="content")
        else:  # older Streamlit
            components.html(page, height=1060, scrolling=True)

st.markdown('<div class="footer">★ Hotel Cancellation Risk Manager · decision support, never a reason to refuse a guest ★</div>', unsafe_allow_html=True)
