# 🏨 Hotel Cancellation Risk Manager

A machine-learning decision-support tool. When a hotel booking is confirmed, it estimates the **probability that the booking will be cancelled** and explains **why**, so the reservations team can act early (send a reminder, ask the guest to confirm, adjust the overbooking buffer).

*Project idea #36 (Travel & Hospitality) · Task: supervised binary classification · Final model: Random Forest + isotonic calibration · App: Streamlit*

![Workflow](docs/diagrams/ml_workflow.png)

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
├── RUN_APP.bat                   ← Windows: double-click to install the app libraries and open the app
├── requirements.txt              ← dependencies
├── docs/
│   ├── REQUIREMENTS_CHECKLIST.md ← every requirement → where it is answered
│   ├── DISCUSSION_GUIDE.md   ← viva guide: What / Why / Output / Interpretation / Benefit / Limitations for every key piece of code
│   ├── CHANGES.md            ← exactly what was added or changed compared with the original repository
│   ├── FEATURES.md           ← features created / modified / removed, with and without comparison, SHAP ranking
│   ├── diagrams/ml_workflow.png
│   └── screenshots/          ← app screenshots
├── demo/
│   ├── app_demo.mp4          ← 72 s demo video (original soundtrack)
│   └── scripts/              ← how the video was made (reference only)
├── data/
│   ├── raw/hotel_bookings.csv          ← original dataset (unchanged)
│   ├── processed/hotel_bookings_clean.csv  ← output of Notebook 01
│   ├── sample/sample_bookings.csv      ← example file for the app's batch tab
│   └── game/game_pool.json             ← 300 test bookings for the "Beat the AI" tab
├── notebooks/                    ← run in order 01 → 04
│   ├── 00_Full_Project.ipynb     ← all notebooks in one file, sections 01 → 08 like the requirements (for the discussion)
│   ├── 01_Problem_Data_Understanding_Cleaning.ipynb
│   ├── 02_EDA.ipynb
│   ├── 02b_EDA_Bonus.ipynb       ← optional EDA items: log1p, pairplot, PCA, automated report
│   ├── 03_Preprocessing_and_Modeling.ipynb
│   └── 04_Evaluation_Reliability_XAI.ipynb
├── src/
│   ├── hotel_features.py         ← shared code: cleaning, feature engineering, pipeline, input validation
│   ├── predict.py                ← loads the saved model and scores example bookings (inference test)
│   ├── make_game_pool.py         ← builds data/game/game_pool.json for the game tab (~10 min, SHAP)
│   ├── build_full_notebook.py    ← rebuilds notebooks/00_Full_Project.ipynb from the five notebooks
│   └── train_final_model.py      ← rebuilds the saved model on your own machine (~1 min)
├── models/
│   ├── hotel_cancel_model.joblib ← full fitted pipeline + calibrator + threshold
│   ├── model_metadata.json       ← input schema, categories, metrics, versions
│   └── selection.json            ← chosen model and hyper-parameters (from Notebook 03)
├── app/
│   ├── app.py                    ← Streamlit application (vintage-hotel theme)
│   ├── game/game.html            ← the "Beat the AI" game (HTML + JavaScript, sounds made in the browser)
│   └── static/fonts/             ← bundled fonts (SIL Open Font License), so the app looks the same offline
├── .streamlit/
│   └── config.toml               ← app colours, font, static file serving for the bundled fonts
└── reports/
    ├── 02b_automated_eda_report.html ← automated EDA report (open in a browser)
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
   - **Optional extras (NB 02b):** skewness before/after `log1p` (it helps `lead_time` and `total_nights`, but not `adr` or zero-inflated counts), a pairplot coloured by cancellation, a PCA (8 numeric features; 2 components explain about 41%, 5 reach 80%) and an automated EDA report (`reports/02b_automated_eda_report.html`). Leakage columns are excluded.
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

Use Python 3.11 or newer (3.13 and 3.14 both work) and open a terminal **inside this folder**:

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

On Windows you can instead double-click **`RUN_APP.bat`**: it installs the app's libraries (`app/requirements.txt`) and starts the app.

Your browser opens at **http://localhost:8501**. Then:

* **Single booking** tab: fill in the form and click **Estimate cancellation risk**.
* **Batch (CSV upload)** tab: upload `data/sample/sample_bookings.csv`, or your own file with the same columns, and download the scored results.
* **About the model** tab: metrics, removed leakage columns, limitations.
* **Beat the AI** tab: a game. You and the model guess the same real test bookings (5, 10 or 20 rounds, mixed or hard only); after each guess the AI's sealed answer opens, the real outcome is stamped on the booking, and the top SHAP reasons explain the AI's call. The AI says "cancel" when the risk is at or above the sidebar threshold. Turn the sound on in the game for the pen, stamp and bell effects.
* Everything works with no internet: the fonts are bundled in `app/static/fonts/` and the game's sounds are generated in the browser.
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

**For the discussion, open `notebooks/00_Full_Project.ipynb`.** It holds all five notebooks in one file, split into the same sections as the requirements (01 → 08), with a clickable contents list at the top and a comment on every code line. Its outputs are saved, so you do not need to run it; running it all takes about 20 minutes. After editing any of the five notebooks, rebuild it with `python src/build_full_notebook.py`.

The bonus notebook `02b_EDA_Bonus.ipynb` is optional. Its automated report uses `ydata-profiling`, which needs Python 3.13 or older; on Python 3.14 `pip` skips it automatically, and everything else still works.

### 5.5 Deploy online (Streamlit Community Cloud, free)

The app can be put online so anyone can open it from a link.

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with the GitHub account that owns this repository.
2. Click **Create app** → **Deploy a public app from GitHub**.
3. Repository: `maroo2007/Hotel-Cancellation-Risk-Manager`, branch: `main`, main file path: `app/app.py`.
4. Optional: in **Advanced settings**, choose Python **3.12** or **3.13**.
5. Click **Deploy**. The first build takes a few minutes.

Community Cloud installs `app/requirements.txt` (the file next to the app takes priority over the root file). It contains only what the app needs, without the notebook and bonus libraries, so the build is faster. The app uses about 0.9 GB of memory, which fits the free tier.

---

## 6. Responsible use

The score supports staff decisions. It must **never** be used to refuse a booking or to treat guests differently because of their nationality or any personal characteristic. Use it for actions that are harmless to the guest, such as a confirmation email or a reminder. Re-train and monitor it before using it on new data, a new season or another hotel.

## 7. Application preview

![Booking form](docs/screenshots/app_form.png)
![Result with SHAP explanation](docs/screenshots/app_result.png)

The interface uses a vintage-hotel theme (colours in `.streamlit/config.toml` and the CSS block at the top of `app/app.py`). The prediction logic is unchanged.

## 8. Figures gallery

All figures are in `reports/figures/`; tables behind them are in `reports/tables/`. Features are documented in [docs/FEATURES.md](docs/FEATURES.md). Demo video: [demo/app_demo.mp4](demo/app_demo.mp4).

**Data and cleaning (NB 01)**

![Target balance](reports/figures/01_target_balance.png)
![Missing values](reports/figures/01_missing_values.png)
![Outliers](reports/figures/01_outlier_boxplots.png)
![Quality before and after](reports/figures/01_quality_before_after.png)

**EDA (NB 02 and 02b)**

![Numeric histograms](reports/figures/02_numeric_histograms.png)
![Boxplots](reports/figures/02_boxplots.png)
![Categorical counts](reports/figures/02_categorical_counts.png)
![Cancellation rate by category](reports/figures/02_cancel_rate_by_category.png)
![Correlation heatmap](reports/figures/02_correlation_heatmap.png)
![Scatter plots](reports/figures/02_scatter.png)
![Numeric features vs target](reports/figures/02_numeric_vs_target.png)
![Lead time and seasonality](reports/figures/02_leadtime_seasonality.png)
![log1p before and after](reports/figures/02b_log1p_before_after.png)
![Pairplot](reports/figures/02b_pairplot.png)
![PCA](reports/figures/02b_pca.png)

**Models (NB 03)**

![Default train vs validation](reports/figures/03_default_train_vs_val.png)
![Tuning search](reports/figures/03_tuning_search.png)
![Default vs tuned](reports/figures/03_default_vs_tuned.png)
![With and without new features](reports/figures/03_with_without_features.png)

**Evaluation and explainability (NB 04)**

![Test evaluation](reports/figures/04_test_evaluation.png)
![Calibration and threshold](reports/figures/04_calibration_threshold.png)
![Reliability](reports/figures/04_test_reliability.png)
![Risk by class](reports/figures/04_risk_by_class.png)
![SHAP global bar](reports/figures/04_shap_global_bar.png)
![SHAP beeswarm](reports/figures/04_shap_beeswarm.png)
![SHAP local 1](reports/figures/04_shap_local_1.png)
![SHAP local 2](reports/figures/04_shap_local_2.png)
![SHAP local 3](reports/figures/04_shap_local_3.png)
