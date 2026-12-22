# What was added to the original repository

Every file of the original repository is still here. Nothing was deleted.

## Added files
| Path | What it is |
|---|---|
| `notebooks/02b_EDA_Bonus.ipynb` | optional EDA items: log1p transformation, pairplot, PCA, automated report |
| `reports/02b_automated_eda_report.html` | ydata-profiling report |
| `reports/figures/02b_*.png` (3) and `reports/tables/02b_*.csv` (3) | outputs of notebook 02b |
| `.streamlit/config.toml` | colours and font of the app |
| `docs/DISCUSSION_GUIDE.md` | viva guide: What / Why / Output / Interpretation / Benefit / Limitations |
| `docs/FEATURES.md` | features created / modified / removed, with and without comparison, SHAP ranking |
| `docs/diagrams/ml_workflow.png` | workflow diagram |
| `docs/screenshots/` (2) | app screenshots |
| `demo/app_demo.mp4`, `demo/README.md`, `demo/scripts/` | 72 s demo video (real app captures + animated explanations, original soundtrack) and how it was made |

## Changed files
| Path | Change |
|---|---|
| `app/app.py` | vintage-hotel look (CSS block at the top, hero banner, styled result card and chart colours). Prediction logic is unchanged |
| `README.md` | workflow diagram, bonus notes, app preview, figures gallery, updated structure tree |
| `docs/REQUIREMENTS_CHECKLIST.md` | added the optional EDA items |
| `requirements.txt` | added `ydata-profiling` (only needed to re-run notebook 02b) |

Untouched: all of `src/`, `models/`, `data/`, notebooks 01 to 04, and every original figure and table.

## Fixes before submission
| Path | Fix |
|---|---|
| `requirements.txt` | `ydata-profiling` only installs on Python 3.13 or older (it has no Python 3.14 release), plus `setuptools<81` because it still imports `pkg_resources`. Before this, `pip install -r requirements.txt` failed completely on Python 3.14 |
| `app/app.py` | the text on the "Estimate cancellation risk" and "Download results" buttons was dark on dark; it is now cream (two CSS lines, no logic change) |
| `docs/REQUIREMENTS_CHECKLIST.md` | the "Short demo" row now points to `demo/app_demo.mp4` |
| `docs/DISCUSSION_GUIDE.md` | removed an untested number (leakage AUC "0.99"), clarified the CV vs test sentence, explained why the example risk changes with today's date, corrected the feature count |
| `docs/diagrams/ml_workflow.png` | "9 features created" corrected to 10 |
| `README.md` | Python version note, bonus notebook 02b marked optional, demo length |

## Added: "Beat the AI" game tab
| Path | What |
|---|---|
| `app/game/game.html` | the game: guess a real test booking, the AI's sealed answer opens, the real outcome is stamped, SHAP reasons explain the AI's call; pen-writing animation and sound effects made in the browser |
| `src/make_game_pool.py` | builds `data/game/game_pool.json`: 150 cancelled + 150 stayed bookings from the same untouched test split (random_state=42), with the model's probability and top SHAP reasons |
| `app/app.py` | fourth tab "Beat the AI"; fonts now load from `app/static/fonts/` instead of Google Fonts, so the app works offline |
| `.streamlit/config.toml` | `enableStaticServing = true` to serve the bundled fonts |
| `app/static/fonts/` | Playfair Display and Cormorant Garamond (SIL Open Font License, `OFL.txt`) |

Untouched: the model, the data, the notebooks and their results.
