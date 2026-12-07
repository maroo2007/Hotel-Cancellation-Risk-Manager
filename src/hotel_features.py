"""Shared code for the Hotel Cancellation Risk Manager.

Used by the notebooks AND by the Streamlit app, so the trained pipeline and the app
always use exactly the same cleaning rules, feature definitions and column lists.

Prediction moment: when a booking is confirmed. Only information known at that moment
is allowed as model input (see LEAKAGE_COLUMNS for what is excluded and why).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "hotel_bookings.csv"
CLEAN_PATH = ROOT / "data" / "processed" / "hotel_bookings_clean.csv"
SEED = 42
TARGET = "is_canceled"

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]

# Columns that are only known AFTER the booking outcome (or later in the booking life) -> never model inputs.
LEAKAGE_COLUMNS = {
    "reservation_status": "final status (Canceled / Check-Out / No-Show) = the answer itself",
    "reservation_status_date": "date of the final status, set when the booking is cancelled or checked out",
    "assigned_room_type": "room assigned at check-in; differs from the reserved room almost only for guests who arrived",
    "booking_changes": "changes accumulate until check-in or cancellation, so the value is not known at booking time",
    "required_car_parking_spaces": "0 of 7,300+ bookings with a parking request were cancelled: almost certainly recorded at arrival",
}
# ID-like columns: codes with hundreds of levels, kept only as 'has agent / has company' flags.
ID_LIKE_COLUMNS = ["agent", "company"]

# Raw (cleaned) columns the saved pipeline expects as input. The app collects exactly these.
MODEL_INPUT_COLUMNS = [
    "hotel", "lead_time", "arrival_date_year", "arrival_date_month", "arrival_date_week_number",
    "arrival_date_day_of_month", "stays_in_weekend_nights", "stays_in_week_nights", "adults", "children",
    "babies", "meal", "country", "market_segment", "distribution_channel", "is_repeated_guest",
    "previous_cancellations", "previous_bookings_not_canceled", "reserved_room_type", "deposit_type",
    "agent", "company", "days_in_waiting_list", "customer_type", "adr", "total_of_special_requests",
]

# ---------------------------------------------------------------- feature sets
# "base"       = cleaned original columns only (no new features)
# "engineered" = with the new row-wise features (used by the final model)
FEATURE_SETS = {
    "base": {
        "numeric": ["lead_time", "stays_in_weekend_nights", "stays_in_week_nights", "adults", "children", "babies",
                    "adr", "previous_cancellations", "previous_bookings_not_canceled", "days_in_waiting_list",
                    "total_of_special_requests", "arrival_date_week_number",
                    "arrival_date_day_of_month"],
        "binary": ["is_repeated_guest"],
        "categorical": ["hotel", "meal", "country", "market_segment", "distribution_channel",
                        "reserved_room_type", "deposit_type", "customer_type", "arrival_date_month"],
    },
    "engineered": {
        "numeric": ["lead_time", "stays_in_weekend_nights", "total_nights", "adults", "total_guests", "adr",
                    "adr_per_person", "previous_cancellations", "previous_bookings_not_canceled",
                    "prev_cancel_rate", "days_in_waiting_list", "total_of_special_requests", "month_sin", "month_cos"],
        "binary": ["is_repeated_guest", "has_children", "has_agent", "has_company", "is_weekend_stay"],
        "categorical": ["hotel", "meal", "country", "market_segment", "distribution_channel",
                        "reserved_room_type", "deposit_type", "customer_type", "arrival_weekday"],
    },
}

NEW_FEATURES = {
    "total_nights": "stays_in_weekend_nights + stays_in_week_nights",
    "total_guests": "adults + children + babies",
    "has_children": "1 if children + babies > 0",
    "adr_per_person": "adr / total_guests (price paid per guest per night)",
    "prev_cancel_rate": "previous_cancellations / all previous bookings (0 if no history)",
    "has_agent": "1 if booked through a travel agent (agent ID present)",
    "has_company": "1 if paid by a company (company ID present)",
    "is_weekend_stay": "1 if the stay includes at least one weekend night",
    "arrival_weekday": "day of the week of the arrival date (from year / month / day)",
    "month_sin, month_cos": "arrival month placed on a circle (December is next to January)",
}


# ---------------------------------------------------------------- loading & cleaning
def load_raw(path: Path | str = RAW_PATH) -> pd.DataFrame:
    """Read the original CSV. 'NULL' (agent/company) and 'NA' (children) are the file's missing-value markers."""
    return pd.read_csv(path, keep_default_na=False, na_values=["NULL", "NA", ""])


def clean_bookings(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Apply the documented cleaning rules. Returns (clean_df, step_log).

    Rule of thumb: impossible values become NaN (filled later by the pipeline, learned on train only);
    rows are removed only when the whole record is invalid or an exact duplicate.
    """
    df = raw.copy()
    log = []

    def note(step, action, n):
        log.append({"step": step, "action": action, "rows / cells affected": int(n), "rows after": len(df)})

    # 1. inconsistent labels
    n = int((df["meal"] == "Undefined").sum())
    df["meal"] = df["meal"].replace("Undefined", "SC")
    note("labels", "meal 'Undefined' -> 'SC' (both mean 'no meal package' in the dataset description)", n)

    for col in ["market_segment", "distribution_channel"]:
        n = int((df[col] == "Undefined").sum())
        df[col] = df[col].replace("Undefined", np.nan)
        note("labels", f"{col} 'Undefined' -> missing (filled as 'Missing' category in the pipeline)", n)

    n = int((df["country"] == "CN").sum())
    df["country"] = df["country"].replace("CN", "CHN")
    note("labels", "country 'CN' (2-letter code, all others are 3-letter ISO) -> 'CHN'", n)

    # 2. exact duplicates (all 32 columns identical)
    n = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    note("duplicates", "drop rows identical in all 32 columns (no booking ID exists to tell them apart)", n)

    # 3. invalid records / values
    guests = df["adults"] + df["children"].fillna(0) + df["babies"]
    n = int((guests == 0).sum())
    df = df[guests > 0].reset_index(drop=True)
    note("invalid", "drop bookings with 0 adults, 0 children and 0 babies (no guest)", n)

    rules = [
        ("adr", (df["adr"] < 0) | (df["adr"] > 1000), "adr < 0 or > 1000 (one -6.38 and one 5400; next highest is 510)"),
        ("adults", df["adults"] > 6, "adults > 6 in one room (10-55: group lists entered as one booking)"),
        ("children", df["children"] > 5, "children > 5 (one row with 10)"),
        ("babies", df["babies"] > 5, "babies > 5 (rows with 9 and 10)"),
        ("required_car_parking_spaces", df["required_car_parking_spaces"] > 3, "more than 3 parking spaces (two rows with 8)"),
    ]
    for col, mask, why in rules:
        n = int(mask.sum())
        df.loc[mask, col] = np.nan
        note("invalid", f"{col}: {why} -> missing", n)

    df["agent"] = df["agent"].astype("Int64")
    df["company"] = df["company"].astype("Int64")
    return df, pd.DataFrame(log)


# ---------------------------------------------------------------- feature engineering (row-wise only)
def add_features(X: pd.DataFrame, feature_set: str = "engineered") -> pd.DataFrame:
    """Build model features from raw cleaned columns. Uses only the same row -> safe before / inside any split."""
    X = X.copy()
    if feature_set == "engineered":
        children = pd.to_numeric(X["children"], errors="coerce")
        babies = pd.to_numeric(X["babies"], errors="coerce")
        adults = pd.to_numeric(X["adults"], errors="coerce")
        X["total_nights"] = X["stays_in_weekend_nights"] + X["stays_in_week_nights"]
        X["total_guests"] = adults + children.fillna(0) + babies.fillna(0)
        X["has_children"] = ((children.fillna(0) + babies.fillna(0)) > 0).astype(int)
        X["adr_per_person"] = X["adr"] / X["total_guests"].where(X["total_guests"] > 0)
        hist = X["previous_cancellations"] + X["previous_bookings_not_canceled"]
        X["prev_cancel_rate"] = (X["previous_cancellations"] / hist.where(hist > 0)).fillna(0.0)
        X["has_agent"] = X["agent"].notna().astype(int)
        X["has_company"] = X["company"].notna().astype(int)
        X["is_weekend_stay"] = (X["stays_in_weekend_nights"] > 0).astype(int)
        month_num = X["arrival_date_month"].map({m: i + 1 for i, m in enumerate(MONTHS)})
        X["month_sin"] = np.sin(2 * np.pi * month_num / 12)
        X["month_cos"] = np.cos(2 * np.pi * month_num / 12)
        dates = pd.to_datetime(dict(year=X["arrival_date_year"], month=month_num, day=X["arrival_date_day_of_month"]),
                               errors="coerce")
        X["arrival_weekday"] = dates.dt.day_name()
    cols = FEATURE_SETS[feature_set]
    out = X[cols["numeric"] + cols["binary"] + cols["categorical"]].copy()
    for c in cols["numeric"] + cols["binary"]:
        out[c] = pd.to_numeric(out[c], errors="coerce").astype(float)
    for c in cols["categorical"]:
        out[c] = out[c].astype(object).where(out[c].notna(), np.nan)
    return out


def build_preprocessor(feature_set: str = "engineered", min_frequency: int = 100) -> ColumnTransformer:
    """Imputation, scaling and encoding. Everything that learns a number is fitted on training data only."""
    cols = FEATURE_SETS[feature_set]
    numeric = Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    binary = Pipeline([("impute", SimpleImputer(strategy="most_frequent"))])
    categorical = Pipeline([
        ("impute", SimpleImputer(strategy="constant", fill_value="Missing")),
        # rare categories (e.g. ~140 countries with few bookings) are merged into one 'infrequent' column;
        # a category never seen in training is mapped to that column instead of crashing.
        ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=min_frequency,
                                 sparse_output=False)),
    ])
    pre = ColumnTransformer([("num", numeric, cols["numeric"]),
                             ("bin", binary, cols["binary"]),
                             ("cat", categorical, cols["categorical"])],
                            verbose_feature_names_out=False)
    return pre.set_output(transform="pandas")


def build_pipeline(estimator, feature_set: str = "engineered") -> Pipeline:
    """raw cleaned booking columns -> features -> preprocessing -> model."""
    from sklearn.base import clone
    return Pipeline([
        ("features", FunctionTransformer(add_features, kw_args={"feature_set": feature_set})),
        ("preprocess", build_preprocessor(feature_set)),
        ("model", clone(estimator)),
    ])


# ---------------------------------------------------------------- input validation (used by the app)
NUMERIC_RANGES = {  # field: (min, max) allowed in the app, based on the cleaned data
    "lead_time": (0, 740), "stays_in_weekend_nights": (0, 20), "stays_in_week_nights": (0, 50),
    "adults": (0, 6), "children": (0, 5), "babies": (0, 5), "previous_cancellations": (0, 30),
    "previous_bookings_not_canceled": (0, 80), "days_in_waiting_list": (0, 400), "adr": (0, 1000),
    "total_of_special_requests": (0, 5),
}


def validate_booking(record: dict, known_categories: dict | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for one booking. Errors block the prediction; warnings are shown to the user."""
    errors, warnings = [], []
    for col in MODEL_INPUT_COLUMNS:
        if col in ("agent", "company"):
            continue  # optional by design (None = no agent / no company)
        if record.get(col) is None or (isinstance(record.get(col), str) and not record[col].strip()):
            errors.append(f"'{col}' is required.")
    for col, (lo, hi) in NUMERIC_RANGES.items():
        v = record.get(col)
        if v is None:
            continue
        try:
            v = float(v)
        except (TypeError, ValueError):
            errors.append(f"'{col}' must be a number.")
            continue
        if not lo <= v <= hi:
            errors.append(f"'{col}' must be between {lo} and {hi} (got {v:g}).")
    try:
        if (float(record.get("adults") or 0) + float(record.get("children") or 0) + float(record.get("babies") or 0)) == 0:
            errors.append("A booking needs at least one guest.")
        if float(record.get("stays_in_weekend_nights") or 0) + float(record.get("stays_in_week_nights") or 0) == 0:
            warnings.append("0 nights: treated as a day-use booking (rare in the training data).")
    except (TypeError, ValueError):
        pass
    if record.get("arrival_date_month") not in MONTHS:
        errors.append("'arrival_date_month' must be a full English month name.")
    if known_categories:
        for col, cats in known_categories.items():
            v = record.get(col)
            if v is not None and v not in cats:
                warnings.append(f"'{col}' = '{v}' was rare or unseen in training; it is treated as 'other'.")
    return errors, warnings


# ---------------------------------------------------------------- saved model bundle helpers
def predict_risk(bundle: dict, X: pd.DataFrame) -> np.ndarray:
    """Cancellation risk for raw booking rows: pipeline probability, then the isotonic calibration if present."""
    p = bundle["pipeline"].predict_proba(X[MODEL_INPUT_COLUMNS])[:, 1]
    cal = bundle.get("calibrator")
    return cal.predict(p) if cal is not None else p


def record_to_frame(record: dict) -> pd.DataFrame:
    """One booking (dict of raw fields) -> one-row DataFrame with the exact model input schema and dtypes."""
    row = {c: record.get(c) for c in MODEL_INPUT_COLUMNS}
    df = pd.DataFrame([row])
    for c in ["agent", "company"]:
        df[c] = pd.array([None if row[c] in (None, "") else int(row[c])], dtype="Int64")
    num = [c for c in MODEL_INPUT_COLUMNS if c not in ("hotel", "arrival_date_month", "meal", "country", "market_segment",
                                                       "distribution_channel", "reserved_room_type", "deposit_type",
                                                       "customer_type", "agent", "company")]
    for c in num:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df
