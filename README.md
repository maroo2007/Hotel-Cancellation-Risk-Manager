# 🏨 Hotel Cancellation Risk Manager

A machine-learning decision-support tool. When a hotel booking is confirmed, it estimates the **probability that the booking will be cancelled** and explains **why**, so the reservations team can act early (send a reminder, ask the guest to confirm, adjust the overbooking buffer).

*Project idea #36 (Travel & Hospitality) · Task: supervised binary classification · Final model: Random Forest + isotonic calibration · App: Streamlit*

---

## 1. Results at a glance (untouched test set, 17,446 bookings)

| Metric | Value | Success criterion (set in Notebook 01) |
|---|---|---|
| ROC-AUC | **0.883** (95 % CI 0.878–0.888) | ≥ 0.85 ✅ |
| Recall (cancellations caught) | **0.761** | ≥ 0.70 ✅ |
| Precision | **0.630** | ≥ 0.60 ✅ |
| F1 | 0.690 | dummy baseline F1 = 0 ✅ |
| Accuracy | 0.811 | dummy "never cancels" = 0.725 ✅ |
| Calibration error (ECE) | 0.005 | the score is a real probability |
| CV ROC-AUC (training) | 0.876 ± 0.001 | small CV → test gap ✅ |

Decision threshold = **0.357**. It was chosen as the threshold with the best F1 on training out-of-fold predictions, never on the test set.

**Main drivers (SHAP + permutation importance):** guest country, lead time, market segment (online agencies), number of special requests, customer type and price.

**Known limitation:** trained on two Portuguese hotels (2015–2017). A model trained on 2015–16 reaches ROC-AUC 0.79 on 2017, so it should be re-trained regularly.

---

## 2. Project structure

```
Hotel-Cancellation-Risk-Manager/
├── README.md                     ← this file (workflow, provenance, launch guide)
├── requirements.txt              ← dependencies
├── docs/
│   └── REQUIREMENTS_CHECKLIST.md ← every requirement → where it is answered
├── data/
│   ├── raw/hotel_bookings.csv          ← original dataset (unchanged)
│   ├── processed/hotel_bookings_clean.csv  ← output of Notebook 01
│   └── sample/sample_bookings.csv      ← example file for the app's batch tab
├── notebooks/                    ← run in order 01 → 04
│   ├── 01_Problem_Data_Understanding_Cleaning.ipynb
│   ├── 02_EDA.ipynb
│   ├── 03_Preprocessing_and_Modeling.ipynb
│   └── 04_Evaluation_Reliability_XAI.ipynb
├── src/
│   ├── hotel_features.py         ← shared code: cleaning, feature engineering, pipeline, input validation
│   ├── predict.py                ← loads the saved model and scores example bookings (inference test)
│   └── train_final_model.py      ← rebuilds the saved model on your own machine (~1 min)
├── models/
│   ├── hotel_cancel_model.joblib ← full fitted pipeline + calibrator + threshold
│   ├── model_metadata.json       ← input schema, categories, metrics, versions
│   └── selection.json            ← chosen model and hyper-parameters (from Notebook 03)
├── app/
│   └── app.py                    ← Streamlit application
└── reports/
    ├── figures/                  ← every plot from the notebooks (PNG)
    └── tables/                   ← every result table (CSV)
```

---

## 3. Dataset provenance

| | |
|---|---|
| Name | **Hotel Booking Demand** |
| Original paper | N. Antonio, A. de Almeida & L. Nunes (2019). *Hotel booking demand datasets*. **Data in Brief** 22, 41–49. doi:10.1016/j.dib.2018.11.126 |
| Download page | Kaggle: https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand |
| File used | `hotels.csv` (an identical copy from the TidyTuesday mirror), saved as `data/raw/hotel_bookings.csv`. MD5 `5bf588c5a949443e021fb7c847d31b27` |
| Collection | exported from the property-management systems of two real hotels in Portugal: a Resort Hotel (Algarve) and a City Hotel (Lisbon) |
| Period | arrivals between 1 July 2015 and 31 August 2017 |
| Size | 119,390 rows × 32 columns → 87,230 rows after cleaning (exact duplicates removed) |
| License | open access, CC BY 4.0; personal identifiers removed by the authors |

---

## 4. Workflow (what was done and why)

1. **Problem and data understanding (NB 01).** The prediction is made *at booking time*, so any column that is only known later is **leakage** and is removed. This applies to `reservation_status`, `reservation_status_date`, `assigned_room_type`, `booking_changes` and `required_car_parking_spaces`: in the data, a parking request means a 0 % cancellation rate. The ID-like columns `agent` and `company` become yes/no flags.
2. **Cleaning (NB 01).**
   * Fixed misleading labels (`Undefined` meal → `SC`; `CN` → `CHN`).
   * Removed 31,994 exact duplicates (otherwise 31.5 % of test rows would have a twin in train), and rows with zero guests.
   * Set impossible values (negative or extreme price, 10+ children, …) to missing.
   * All before/after checks are documented.
3. **EDA (NB 02).**
   * Distributions, cancellation rate per category, statistical tests, correlation, VIF (multicollinearity) and rare categories.
   * At least three evidence-based insights, e.g. lead time, the Non-Refund paradox, special requests and online agencies.
4. **Preprocessing (NB 03).**
   * Stratified 80/20 split.
   * Everything is inside one scikit-learn `Pipeline` (imputation, scaling, one-hot encoding with rare categories grouped), so it is fitted **on training data only**.
   * New features: total nights, price per person, previous-cancel rate, season (sin/cos), weekday, flags. They were tested *with vs without*.
   * Class imbalance (27.5 % cancelled) is handled with class weights and threshold tuning.
5. **Models (NB 03).**
   * Logistic Regression, KNN and Random Forest, each first as a default baseline.
   * Stratified 5-fold CV, train-vs-validation gap, fit and predict time, and model complexity.
   * Hyper-parameter search on training data only, then default vs tuned.
   * Random Forest selected (best and most stable validation AUC).
6. **Evaluation (NB 04).**
   * Isotonic calibration and threshold chosen on training out-of-fold predictions.
   * The test set is used **once** (enforced in code).
   * Confusion matrices, ROC and PR curves, bootstrap confidence intervals, error analysis by segment and the most confident mistakes, a reliability curve and a time-shift check.
7. **Explainable AI (NB 04).**
   * SHAP global (bar + beeswarm) and local (3 explained bookings), confirmed by permutation importance.
   * Plain-language reading, comparison with hotel-industry knowledge, and a bias/limitations discussion (nationality must never be used to treat guests differently).
8. **Application (`app/app.py`).** Loads the saved pipeline, validates input with friendly messages, shows the probability, a HIGH/low label and the SHAP reasons in plain words. It can also score a whole CSV.

---

## 5. How to run

### 5.1 Install (once)

Use Python 3.10+ and open a terminal **inside this folder**:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 5.2 Launch the app

```bash
streamlit run app/app.py
```

Your browser opens at **http://localhost:8501**. Then:

* **Single booking** tab: fill in the form and click **Estimate cancellation risk**.
* **Batch (CSV upload)** tab: upload `data/sample/sample_bookings.csv`, or your own file with the same columns, and download the scored results.
* **About the model** tab: metrics, removed leakage columns, limitations.
* The sidebar lets you move the decision threshold.

> **If the app says the model cannot be loaded** (for example a different scikit-learn version), rebuild it on your machine. It takes about 1 minute and gives the same results:
> ```bash
> python src/train_final_model.py
> ```

### 5.3 Quick test without the browser

```bash
python src/predict.py
```

It should end with `inference OK`.

### 5.4 Re-run the notebooks

```bash
jupyter notebook notebooks/
```

Run them in order 01 → 04. Notebook 04 takes about 10 minutes because of SHAP.

---

## 6. Responsible use

The score supports staff decisions. It must **never** be used to refuse a booking or to treat guests differently because of their nationality or any personal characteristic. Use it for actions that are harmless to the guest, such as a confirmation email or a reminder. Re-train and monitor it before using it on new data, a new season or another hotel.
