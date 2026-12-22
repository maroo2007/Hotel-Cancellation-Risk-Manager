"""Build the booking pool for the "Beat the AI" game tab.

Run from the project root:   python src/make_game_pool.py
Writes data/game/game_pool.json: bookings from the untouched TEST split (same split as training,
random_state=42), each with the model's calibrated probability, the real outcome and the top SHAP reasons.
The app only reads this file, so the game needs no SHAP work while you play.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import joblib  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import shap  # noqa: E402
from sklearn.model_selection import train_test_split  # noqa: E402

import hotel_features as hf  # noqa: E402

PER_CLASS = 150  # 150 cancelled + 150 that stayed: a balanced, playable mix
OUT = ROOT / "data" / "game" / "game_pool.json"

COUNTRIES = {
    "PRT": "Portugal", "GBR": "the UK", "FRA": "France", "ESP": "Spain", "DEU": "Germany", "ITA": "Italy",
    "IRL": "Ireland", "BEL": "Belgium", "BRA": "Brazil", "NLD": "the Netherlands", "USA": "the USA",
    "CHE": "Switzerland", "CN": "China", "CHN": "China", "AUT": "Austria", "SWE": "Sweden", "POL": "Poland",
    "ISR": "Israel", "RUS": "Russia", "NOR": "Norway", "ROU": "Romania", "FIN": "Finland", "DNK": "Denmark",
    "AUS": "Australia", "AGO": "Angola", "LUX": "Luxembourg", "MAR": "Morocco", "TUR": "Turkey", "HUN": "Hungary",
    "ARG": "Argentina", "JPN": "Japan", "CZE": "Czechia", "IND": "India", "KOR": "South Korea", "GRC": "Greece",
    "DZA": "Algeria", "SRB": "Serbia", "HRV": "Croatia", "MEX": "Mexico", "IRN": "Iran", "EST": "Estonia",
    "LTU": "Lithuania", "BGR": "Bulgaria", "NZL": "New Zealand", "COL": "Colombia", "UKR": "Ukraine",
    "CAN": "Canada", "CHL": "Chile", "ZAF": "South Africa", "EGY": "Egypt", "SAU": "Saudi Arabia",
    "ARE": "the UAE", "SVN": "Slovenia", "SVK": "Slovakia", "LVA": "Latvia", "ISL": "Iceland", "CYP": "Cyprus",
    "TUN": "Tunisia", "NGA": "Nigeria", "MOZ": "Mozambique", "CPV": "Cape Verde", "PHL": "the Philippines",
}
SEGMENT = {"Online TA": "Online travel agency", "Offline TA/TO": "Offline travel agent", "Groups": "Group booking",
           "Direct": "Booked direct", "Corporate": "Corporate booking", "Complementary": "Complimentary stay",
           "Aviation": "Airline crew booking"}
SEGMENT_SHORT = {"Online TA": "online agency", "Offline TA/TO": "travel agent", "Groups": "group booking",
                 "Direct": "direct booking", "Corporate": "corporate", "Complementary": "complimentary",
                 "Aviation": "airline crew"}
CUSTOMER = {"Transient": "Individual", "Transient-Party": "Linked bookings", "Contract": "Contract", "Group": "Group"}
CHANNEL = {"TA/TO": "Sold by travel agents", "Direct": "Direct channel", "Corporate": "Corporate channel",
           "GDS": "Global booking system", "Undefined": "Unknown channel"}
MEAL = {"BB": "Bed & breakfast", "HB": "Half board", "FB": "Full board", "SC": "No meals", "Undefined": "No meals"}
DEPOSIT = {"No Deposit": "No deposit", "Non Refund": "Non-refundable", "Refundable": "Refundable"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def n_s(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


def country(code):
    if code in (None, "", "Missing") or (isinstance(code, float) and np.isnan(code)):
        return "Unknown"
    return COUNTRIES.get(code, code)


def phrase(feat, r):
    """Plain-language label for one SHAP feature of booking r (a row with raw + engineered columns)."""
    lead, nights = int(r.lead_time), int(r.stays_in_weekend_nights + r.stays_in_week_nights)
    guests = int(r.adults + (r.children or 0) + (r.babies or 0))
    req, prev_c, prev_ok = int(r.total_of_special_requests), int(r.previous_cancellations), int(r.previous_bookings_not_canceled)
    table = {
        "lead_time": "Booked the same day" if lead == 0 else f"Booked {lead} days ahead",
        "deposit_type": DEPOSIT.get(r.deposit_type, r.deposit_type) + (" deposit" if r.deposit_type != "No Deposit" else ""),
        "country": "Country unknown" if country(r.country) == "Unknown" else f"Guest from {country(r.country)}",
        "market_segment": SEGMENT.get(r.market_segment, r.market_segment),
        "total_of_special_requests": "No special requests" if req == 0 else n_s(req, "special request"),
        "previous_cancellations": "No past cancellations" if prev_c == 0 else f"Cancelled {n_s(prev_c, 'time')} before",
        "prev_cancel_rate": f"Past cancel rate {r.prev_cancel_rate:.0%}" if prev_c + prev_ok else "No booking history",
        "adr": f"Price €{r.adr:.0f} a night",
        "adr_per_person": f"€{r.adr_per_person:.0f} per guest a night",
        "customer_type": f"{CUSTOMER.get(r.customer_type, r.customer_type)} customer",
        "distribution_channel": CHANNEL.get(r.distribution_channel, r.distribution_channel),
        "has_agent": "Booked through an agent" if r.has_agent else "No travel agent",
        "has_company": "Paid by a company" if r.has_company else "Not paid by a company",
        "hotel": r.hotel,
        "total_nights": f"{nights}-night stay",
        "stays_in_weekend_nights": n_s(int(r.stays_in_weekend_nights), "weekend night"),
        "stays_in_week_nights": n_s(int(r.stays_in_week_nights), "week night"),
        "season": f"Arriving in {r.arrival_date_month}",
        "arrival_weekday": f"Arriving on a {r.arrival_weekday}",
        "is_repeated_guest": "Returning guest" if r.is_repeated_guest else "First visit",
        "previous_bookings_not_canceled": "No past stays" if prev_ok == 0 else n_s(prev_ok, "past stay"),
        "total_guests": f"Party of {guests}",
        "adults": n_s(int(r.adults), "adult"),
        "has_children": "Travelling with children" if r.has_children else "No children",
        "reserved_room_type": f"Room type {r.reserved_room_type}",
        "meal": MEAL.get(r.meal, r.meal),
        "days_in_waiting_list": "No waiting list" if r.days_in_waiting_list == 0 else f"{int(r.days_in_waiting_list)} days on waiting list",
        "is_weekend_stay": "Includes a weekend" if r.is_weekend_stay else "Weekdays only",
        "arrival_date_week_number": f"Week {int(r.arrival_date_week_number)} of the year",
        "arrival_date_day_of_month": f"Arriving on day {int(r.arrival_date_day_of_month)}",
        "arrival_date_year": f"Arriving in {int(r.arrival_date_year)}",
        "babies": n_s(int(r.babies), "baby"), "children": n_s(int(r.children), "child").replace("childs", "children"),
        "agent": "Booked through an agent" if pd.notna(r.agent) else "No travel agent",
        "company": "Paid by a company" if pd.notna(r.company) else "Not paid by a company",
    }
    return table.get(feat, feat.replace("_", " ").capitalize())


def main():
    df = pd.read_csv(hf.CLEAN_PATH, keep_default_na=False, na_values=[""])
    df["agent"] = df["agent"].astype("Int64")
    df["company"] = df["company"].astype("Int64")
    X, y = df[hf.MODEL_INPUT_COLUMNS], df[hf.TARGET]
    _, X_test, _, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=hf.SEED)

    pick = pd.concat([y_test[y_test == 1].sample(PER_CLASS, random_state=hf.SEED),
                      y_test[y_test == 0].sample(PER_CLASS, random_state=hf.SEED)]).index
    Xp, yp = X_test.loc[pick], y_test.loc[pick]

    bundle = joblib.load(ROOT / "models" / "hotel_cancel_model.joblib")
    meta = json.load(open(ROOT / "models" / "model_metadata.json"))
    prob = hf.predict_risk(bundle, Xp)
    Xt = bundle["pipeline"][:-1].transform(Xp)
    sv = shap.TreeExplainer(bundle["pipeline"].named_steps["model"]).shap_values(Xt, check_additivity=False)
    sv = sv[:, :, 1] if np.ndim(sv) == 3 else sv[1]

    cats = hf.FEATURE_SETS["engineered"]["categorical"]

    def original(col):
        for c in cats:
            if col.startswith(c + "_"):
                return c
        return "season" if col in ("month_sin", "month_cos") else col

    contrib = pd.DataFrame(sv, columns=Xt.columns, index=Xp.index).T.groupby(original).sum().T
    eng = hf.add_features(Xp.copy())
    full = pd.concat([Xp, eng[[c for c in eng.columns if c not in Xp.columns]]], axis=1)

    thr = float(meta["threshold"])
    pool = []
    for i, idx in enumerate(Xp.index):
        r = full.loc[idx]
        top = contrib.loc[idx].sort_values(key=abs, ascending=False).head(6)
        nights = int(r.stays_in_weekend_nights + r.stays_in_week_nights)
        kids = int((r.children or 0) + (r.babies or 0))
        guests = n_s(int(r.adults), "adult") + (f", {kids} {'child' if kids == 1 else 'children'}" if kids else "")
        history = ("Returning guest" if r.is_repeated_guest else "First visit")
        if int(r.previous_cancellations):
            history = f"Cancelled {n_s(int(r.previous_cancellations), 'time')} before"
        p, truth = float(prob[i]), int(yp.loc[idx])
        pool.append({
            "id": int(idx), "hotel": r.hotel, "p": round(p, 4), "truth": truth,
            "hard": bool((p >= thr) != bool(truth) or abs(p - thr) < 0.12),
            "summary": f"{r.hotel.split()[0]} · {'same day' if int(r.lead_time) == 0 else str(int(r.lead_time)) + ' days ahead'} · {SEGMENT_SHORT.get(r.market_segment, r.market_segment)}",
            "fields": [
                ["Arrival", f"{int(r.arrival_date_day_of_month)} {r.arrival_date_month}"],
                ["Booked", "Same day" if int(r.lead_time) == 0 else f"{int(r.lead_time)} days ahead"],
                ["Stay", n_s(nights, "night")],
                ["Guests", guests],
                ["Meal plan", MEAL.get(r.meal, r.meal)],
                ["Country", country(r.country)],
                ["Booked via", SEGMENT.get(r.market_segment, r.market_segment)],
                ["Deposit", DEPOSIT.get(r.deposit_type, r.deposit_type)],
                ["Price", f"€{r.adr:.0f} / night"],
                ["Special requests", "None" if int(r.total_of_special_requests) == 0 else str(int(r.total_of_special_requests))],
                ["Guest history", history],
                ["Customer type", CUSTOMER.get(r.customer_type, r.customer_type)],
            ],
            "reasons": [[phrase(f, r), int(round(v * 100))] for f, v in top.items() if round(v * 100) != 0],
        })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {"source": "untouched test split (random_state=42), 150 cancelled + 150 stayed",
               "test_accuracy": meta["metrics"]["test"]["Accuracy"], "test_size": int(len(X_test)),
               "threshold": thr, "bookings": pool}
    OUT.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    acc = np.mean([(b["p"] >= thr) == bool(b["truth"]) for b in pool])
    print(f"wrote {OUT.relative_to(ROOT)}: {len(pool)} bookings, AI accuracy on this pool {acc:.0%}, "
          f"hard {sum(b['hard'] for b in pool)}")


if __name__ == "__main__":
    main()
