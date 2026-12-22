# Features

Where it comes from: `src/hotel_features.py` (`add_features`, `build_preprocessor`, `LEAKAGE_COLUMNS`) and `reports/tables/03_feature_changes.csv` (Notebook 03 §04.3).

## Created
| Feature | How it is made / why |
|---|---|
| total_nights | stays_in_weekend_nights + stays_in_week_nights |
| total_guests | adults + children + babies |
| has_children | 1 if children + babies > 0 |
| adr_per_person | adr / total_guests (price paid per guest per night) |
| prev_cancel_rate | previous_cancellations / all previous bookings (0 if no history) |
| has_agent | 1 if booked through a travel agent (agent ID present) |
| has_company | 1 if paid by a company (company ID present) |
| is_weekend_stay | 1 if the stay includes at least one weekend night |
| arrival_weekday | day of the week of the arrival date (from year / month / day) |
| month_sin, month_cos | arrival month placed on a circle (December is next to January) |

## Modified
| Feature | How it is made / why |
|---|---|
| country, market_segment, ... (9 categoricals) | missing -> "Missing" category; categories with < 100 training rows grouped into "infrequent"; one-hot encoded |
| 15 numeric features | median imputation + standardisation (mean 0, std 1), fitted on training data |

## Removed
| Feature | How it is made / why |
|---|---|
| stays_in_week_nights, children, babies | replaced by total_nights / total_guests / has_children (exact sums -> infinite VIF) |
| arrival_date_week_number, arrival_date_day_of_month, arrival_date_month | replaced by month_sin / month_cos and arrival_weekday |
| agent, company | ID-like codes; replaced by has_agent / has_company flags |
| arrival_date_year | future years never appear in training; used only to compute the weekday |

## Removed because they leak the answer
These are only known after the booking outcome, so they cannot be used to predict it at booking time.

| Feature | How it is made / why |
|---|---|
| reservation_status | final status (Canceled / Check-Out / No-Show) = the answer itself |
| reservation_status_date | date of the final status, set when the booking is cancelled or checked out |
| assigned_room_type | room assigned at check-in; differs from the reserved room almost only for guests who arrived |
| booking_changes | changes accumulate until check-in or cancellation, so the value is not known at booking time |
| required_car_parking_spaces | 0 of 7,300+ bookings with a parking request were cancelled: almost certainly recorded at arrival |

## Did the new features help? (validation, 5-fold CV)

| Model | Feature set | ROC-AUC | F1 | Recall |
|---|---|---|---|---|
| Logistic Regression | base | 0.8047 ± 0.0020 | 0.5004 | 0.4016 |
| Logistic Regression | engineered | 0.8082 ± 0.0022 | 0.5107 | 0.4113 |
| Random Forest | base | 0.8711 ± 0.0022 | 0.6445 | 0.5786 |
| Random Forest | engineered | 0.8706 ± 0.0014 | 0.6399 | 0.573 |

Reading: the engineered features give a small gain for Logistic Regression (0.8047 to 0.8082) and make no measurable difference for the Random Forest (0.8711 vs 0.8706, inside the noise), which can learn such combinations by itself. They are kept because they are easy to explain to hotel staff (for example length of stay and price per guest). Details: Notebook 03 §05.3.

## What the final model relies on most (mean |SHAP|)

| Rank | Feature | Mean abs SHAP |
|---|---|---|
| 1 | country | 0.120 |
| 2 | lead_time | 0.079 |
| 3 | market_segment | 0.076 |
| 4 | total_of_special_requests | 0.070 |
| 5 | customer_type | 0.039 |
| 6 | adr | 0.024 |
| 7 | adr_per_person | 0.017 |
| 8 | distribution_channel | 0.015 |

Figures: `reports/figures/04_shap_global_bar.png`, `04_shap_beeswarm.png`, `04_shap_local_1..3.png`. Guest country must never be used to treat guests differently (see README §6).
