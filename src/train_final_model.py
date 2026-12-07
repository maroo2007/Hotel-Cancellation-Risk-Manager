"""Rebuild the saved model from the data with YOUR installed library versions.

Use this if `streamlit run app/app.py` says the model cannot be loaded (e.g. a different scikit-learn version).
It repeats the final steps of Notebooks 01, 03 and 04 without the analysis:
clean data -> same 80/20 split -> selected model + parameters (models/selection.json) -> 5-fold out-of-fold scores
-> isotonic calibration + best-F1 threshold -> fit on the training set -> save bundle + metadata.

Run from the project root:   python src/train_final_model.py      (takes a few minutes)
"""
import json
import platform
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import joblib  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import sklearn  # noqa: E402
from sklearn.ensemble import RandomForestClassifier  # noqa: E402
from sklearn.isotonic import IsotonicRegression  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import precision_recall_curve, roc_auc_score  # noqa: E402
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split  # noqa: E402
from sklearn.neighbors import KNeighborsClassifier  # noqa: E402

import hotel_features as hf  # noqa: E402

MOD = ROOT / "models"
if hf.CLEAN_PATH.exists():
    df = pd.read_csv(hf.CLEAN_PATH, keep_default_na=False, na_values=[""])
else:
    df, _ = hf.clean_bookings(hf.load_raw())
    hf.CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(hf.CLEAN_PATH, index=False)
df["agent"] = df["agent"].astype("Int64")
df["company"] = df["company"].astype("Int64")
X, y = df[hf.MODEL_INPUT_COLUMNS], df[hf.TARGET]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=hf.SEED)

sel = json.load(open(MOD / "selection.json"))
est = {"Random Forest": RandomForestClassifier(n_jobs=-1, random_state=hf.SEED),
       "KNN": KNeighborsClassifier(n_jobs=-1),
       "Logistic Regression": LogisticRegression(max_iter=2000, random_state=hf.SEED)}[sel["selected_model"]]
est.set_params(**sel["params"])
pipe = hf.build_pipeline(est)

print("1/3 out-of-fold scores (5 folds) ...")
oof = cross_val_predict(pipe, X_train, y_train, cv=StratifiedKFold(5, shuffle=True, random_state=hf.SEED), method="predict_proba")[:, 1]
cal = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(oof, y_train.values)
pr, rc, th = precision_recall_curve(y_train, cal.predict(oof))
f1 = 2 * pr * rc / (pr + rc + 1e-12)
threshold = float(th[int(np.nanargmax(f1[:-1]))])

print("2/3 fitting on the training set ...")
pipe.fit(X_train, y_train)
bundle = {"pipeline": pipe, "calibrator": cal, "threshold": threshold}
test_auc = roc_auc_score(y_test, hf.predict_risk(bundle, X_test))

print("3/3 saving ...")
meta_path = MOD / "model_metadata.json"
meta = json.load(open(meta_path)) if meta_path.exists() else {}
meta.update({"model": sel["selected_model"], "params": sel["params"], "input_columns": hf.MODEL_INPUT_COLUMNS,
             "threshold": threshold, "rebuilt_locally": True,
             "versions": {"python": platform.python_version(), "scikit-learn": sklearn.__version__,
                          "pandas": pd.__version__, "numpy": np.__version__}})
meta.setdefault("known_categories", {c: sorted(map(str, X_train[c].dropna().unique()))
                                     for c in hf.FEATURE_SETS["engineered"]["categorical"] if c in X_train})
meta.setdefault("frequent_countries", meta["known_categories"]["country"])
meta.setdefault("base_rate_train", float(y_train.mean()))
meta.setdefault("excluded_leakage_columns", hf.LEAKAGE_COLUMNS)
meta.setdefault("metrics", {})
joblib.dump(bundle, MOD / "hotel_cancel_model.joblib", compress=3)
json.dump(meta, open(meta_path, "w"), indent=2, default=str)
print(f"done: test ROC-AUC {test_auc:.4f} | threshold {threshold:.3f} -> models/hotel_cancel_model.joblib")
