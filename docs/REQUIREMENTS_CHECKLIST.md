# Requirements checklist

Every bullet of *ML_Project_Requirements_Final.pdf* is listed below with **where it is answered**.
NB = notebook in `notebooks/`. Section numbers match the headings inside each notebook.

## 01 Problem Definition & Data Understanding (NB 01)
| Requirement | Where |
|---|---|
| Real-world problem, intended users, why ML is useful | NB 01 › *01 · Problem Definition*: the real-world problem, intended users, why machine learning |
| Objectives, expected output, measurable success criteria | NB 01 › *Objectives and measurable success criteria* (5 criteria fixed before modelling) |
| Dataset source, collection method, license, limitations | NB 01 › *Dataset source…* table; README §3 |
| Task type | NB 01 › *Task type, target and expected output* (binary classification) |
| Target and meaningful input features | same section + NB 01 §01.4 |
| Target balance / class frequencies | NB 01 §01.3 (`reports/figures/01_target_balance.png`) |
| IDs, personal identifiers, target leakage | NB 01 §01.4: 5 leakage columns removed, agent/company → flags |
| Who benefits and how the app is used | NB 01 › *Intended users…* |
| Load data, random records, shape, dtypes | NB 01 §01.1–01.2 |
| Column names, statistics, unique-value counts | NB 01 §01.2 and §01.5 |

## 02 Data Cleaning (NB 01)
| Requirement | Where |
|---|---|
| Missing values + justified handling | NB 01 §02.1 (`01_missing_values.png`) |
| Duplicates (only genuine) | NB 01 §02.2: exact duplicates dropped, with the 31.5 % train/test twin argument |
| Invalid values, inconsistent types, misleading labels | NB 01 §02.3 (`Undefined` → SC, CN → CHN, impossible values → missing) |
| Outliers with IQR / Z-score / plots | NB 01 §02.4 (`01_outlier_boxplots.png`, `reports/tables/01_outliers.csv`) |
| Justify keep / cap / transform / remove | NB 01 §02.4 decision table |
| Before/after data-quality evidence | NB 01 §02.5 (`01_quality_before_after.png`, `01_cleaning_log.csv`, `01_quality_before_after.csv`) |

## 03 EDA (NB 02)
| Requirement | Where |
|---|---|
| A: histograms / density plots | NB 02 › *Numerical distributions* (+ skewness & kurtosis table, optional item) |
| A: boxplots | NB 02 › *Boxplots* |
| A: count plots of categorical features | NB 02 › *Count plots* |
| B: correlations / heatmap | NB 02 › *Correlation heatmap* (Spearman) |
| B: scatter plots | NB 02 › *Scatter plots* |
| B: features vs target | NB 02 › *Feature vs target* + *Numeric features vs target* (Mann-Whitney tests) |
| B: GroupBy summaries | NB 02 › *Lead time in bands and seasonality* |
| C: multicollinearity (VIF) | NB 02 › *Multicollinearity (VIF)* (`02_vif_redundant.csv`, `02_vif_final.csv`) |
| C: unusual patterns / invalid combinations | NB 02 › *Unusual patterns and invalid combinations* |
| C: rare categories | NB 02 › *Rare categories* (`02_rare_categories.csv`) → handled with `min_frequency=100` in the encoder |
| D: ≥ 3 evidence-based findings | NB 02 › *Evidence-based findings* table |
| D: explain what each figure shows | an "Observation" cell under every figure in NB 02 |
| D: relate findings to feature design and risks | the *consequence* and *risk* columns of the findings table |

### Optional EDA items (NB 02b)
| Optional item | Where |
|---|---|
| Skewness, kurtosis, useful transformations | NB 02 (skewness/kurtosis table) + NB 02b (`log1p` before/after, `02b_skew_before_after_log1p.csv`) |
| Pairplot | NB 02b › *Pairplot* (`02b_pairplot.png`) |
| PCA | NB 02b › *PCA* (`02b_pca.png`, `02b_pca_variance.csv`, `02b_pca_loadings.csv`) |
| Automated EDA report | `reports/02b_automated_eda_report.html` (ydata-profiling) |

## 04 Data Preprocessing (NB 03)
| Requirement | Where |
|---|---|
| Define X and y | NB 03 §04.1 |
| Appropriate split | NB 03 §04.2: stratified 80/20 (+ time-aware check in NB 04 §5) |
| Fit transforms on training data only | NB 03 §04.4: one `Pipeline`, fitted inside each CV fold |
| New features (ratios, counts, dates) | NB 03 §04.3 (`03_feature_changes.csv`) |
| Record created / modified / removed features | NB 03 §04.3 table |
| With vs without new features | NB 03 §05.3 (`03_with_vs_without_new_features.csv`) |
| Class imbalance without leakage | NB 03 §04.5: class weights inside the model; threshold chosen on training OOF only |

## 05 Build & Train Models (NB 03)
| Requirement | Where |
|---|---|
| Three different algorithms, researched and justified | NB 03 §05.1: Logistic Regression, KNN, Random Forest |
| Same features + pipelines for fair comparison | `src/hotel_features.py › build_pipeline` used for all three |
| Default baselines before tuning | NB 03 §05.4 (`03_cv_default_baselines.csv`) |
| Validation scores, runtime, complexity | NB 03 §05.4/§05.6 tables (fit time, predict time / 1000 rows, model size) |
| Suitable cross-validation | NB 03 §05.2: stratified 5-fold |
| Documented tuning on training data | NB 03 §05.5 (`03_search_*.csv`, `03_tuning_search.png`) |
| Default vs tuned + justified selection | NB 03 §05.6–05.7 (`03_default_vs_tuned.csv`, `models/selection.json`) |

## 06 Evaluation, Error Analysis & Reliability (NB 04)
| Requirement | Where |
|---|---|
| Accuracy, Precision, Recall, F1, ROC-AUC, confusion matrix | NB 04 §3 (`04_test_metrics.csv`, `04_test_evaluation.png`) |
| Error analysis (misclassifications) | NB 04 §4: errors by segment + profile of mistakes + most confident mistakes |
| Reliability: score interpretation, calibration | NB 04 §2 and §5: isotonic calibration, test ECE 0.005, reliability curve, time-shift check |
| Select by validation; test once at the end | NB 04 §3: `score_test_once` guard (assert); selection was done in NB 03 |

## 07 Explainable AI (NB 04)
| Requirement | Where |
|---|---|
| Suitable method | SHAP TreeExplainer (Random Forest) |
| Global behaviour | NB 04 › *SHAP global* (bar + beeswarm) and *permutation importance* |
| Local behaviour | NB 04 › *SHAP local* (3 explained bookings); also live in the app |
| Clear charts + plain language | the plain-language cells under each chart |
| Compare with domain knowledge | NB 04 › *Do the explanations match hotel-industry knowledge?* |
| Bias and limitations | NB 04 › *Bias, fairness and limitations* |

## 08 Application & Deployment (`app/app.py`)
| Requirement | Where |
|---|---|
| Save and reload the full fitted model with preprocessing | `models/hotel_cancel_model.joblib` (pipeline + calibrator + threshold); NB 04 §6 reload test; `src/predict.py` |
| Streamlit interface for the use case | `app/app.py`: single booking form, batch CSV, about tab |
| Validate fields, types, ranges, missing, unknown categories | `hotel_features.validate_booking` (used by the app and `predict.py`) |
| Friendly errors instead of crashing | red error box listing every problem by its form label; unreadable CSV / missing columns handled |
| Same feature schema as the pipeline | the schema is checked on load and shown in the sidebar (`model_metadata.json › input_columns`) |
| Understandable prediction + XAI | probability, HIGH/low label, suggested action, SHAP chart and top reasons in words |
| Calibrated probability only when justified | shown as "probability" only because the test ECE is < 0.03; otherwise the app labels it "risk score" |
| Deploy online or local launch instructions | README §5 |

## Final submission
| Item | Where |
|---|---|
| Organized source code | `src/`, `app/`, `notebooks/` |
| Dataset provenance | README §3, NB 01 |
| Environment / dependency file | `requirements.txt` |
| Written workflow (objectives, EDA, cleaning, features) | README §4 + notebook summaries |
| Baseline/tuned comparison, error analysis, reliability, XAI | NB 03, NB 04 |
| Saved model | `models/` |
| Working app + launch guide | `app/app.py`, README §5 |
| Short demo | `demo/app_demo.mp4` (72 s): form → HIGH-risk case → low-risk case → invalid input → batch CSV → metrics and leakage; see `demo/README.md` |
| Extra: interactive game | "Beat the AI" tab (`app/game/game.html`, data from `src/make_game_pool.py`): the player competes with the model on 300 real test bookings, with the SHAP reasons shown after each round |
| Extra: one notebook for the discussion | `notebooks/00_Full_Project.ipynb`: every notebook in one file, sections 01 → 08 as in this checklist, comments on every code line |
