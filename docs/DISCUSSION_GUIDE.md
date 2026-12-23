# دليل المناقشة: Hotel Cancellation Risk Manager

الدليل ده معمول على الكود الحقيقي في المشروع، وكل رقم فيه متراجع من الملفات (`reports/tables` و`models/model_metadata.json`).
اللجنة غالباً هتسأل على أي سطر كود نفس الأسئلة الستة، فكل بند تحت متجاوب بنفس الترتيب:

| السؤال | معناه |
|---|---|
| **What** | السطر ده بيعمل إيه؟ |
| **Why** | ليه استخدمناه؟ |
| **Output** | إيه النتيجة اللي طلعت؟ |
| **Interpretation** | أفهم النتيجة إزاي؟ |
| **Benefit** | استفدنا إيه في المشروع؟ |
| **Limitations** | حدود الطريقة دي إيه؟ |


### الدليل ده ماشي إزاي مع النوت بوك المجمعة؟

افتحوا **`notebooks/00_Full_Project.ipynb`** وإنتو بتناقشوا: فيها المشروع كله بنفس أرقام الريكويرمنتس (01 → 08)، وفي أولها فهرس تدوس عليه يوديك للجزء، وكل سطر كود عليه تعليق بيقول بيعمل إيه.
الجدول ده بيقولك كل بند في الدليل تلاقيه فين في النوت بوك:

| البند في الدليل | القسم في `00_Full_Project.ipynb` |
|---|---|
| 1. الـ Leakage | 01.4 |
| 2. قراءة الملف والـ missing markers | 01.1 و 02.1 |
| 3. Data cleaning | 02.1 → 02.5 |
| 4. Feature engineering | 04.3 |
| 5. Preprocessing | 04.4 |
| 6. الـ Pipeline الكامل | 04.4 و 05.2 |
| 7. تقسيم البيانات (Train / Test) | 04.2 |
| 8. Cross-Validation | 05.2 |
| 9. اختيار 3 موديلات مختلفة | 05.1 و 05.4 |
| 10. Hyperparameter tuning | 05.5 |
| 11. اختيار الموديل النهائي | 05.6 و 05.7 |
| 12. Out-of-fold predictions + Isotonic calibration | 06.2 |
| 13. اختيار الـ Threshold | 06.2 |
| 14. تقييم الـ test مرة واحدة | 06.3 |
| 15. Metrics | 06.3 |
| 16. Error analysis | 06.4 |
| 17. Time-shift check | 06.5 |
| 18. SHAP | 07.1 و 07.3 |
| 19. Permutation importance | 07.2 |
| 20. حفظ الموديل والتأكد منه | 08.1 |
| 21 → 23. الـ App (التحقق والتنبؤ والـ Batch) | 08.2 |
| لعبة Beat the AI | 08.3 |

---

## 0. قبل أي سؤال: احفظ دول

**المشروع في 20 ثانية:** "بناء على بيانات 87 ألف حجز فندقي، عملنا موديل (Random Forest) بيقدّر احتمال إلغاء الحجز وقت تأكيده، وبيشرح السبب بـ SHAP، وفي app بـ Streamlit للموظف. الموديل حقق ROC-AUC = 0.883 على test مفتوح مرة واحدة بس."

**أرقام لازم تحفظها:**

| الرقم | القيمة |
|---|---|
| البيانات الأصلية | 119,390 صف · 32 عمود · فندقين في البرتغال |
| بعد التنضيف | 87,230 صف (شلنا 31,994 duplicate) |
| Train / Test | 69,784 / 17,446 (stratified 80/20) |
| نسبة الإلغاء | حوالي 27.5% |
| CV ROC-AUC | 0.876 ± 0.001 |
| Test ROC-AUC | 0.883 (95% CI: 0.878 إلى 0.888) |
| Threshold | 0.357 |
| عند الـ threshold | Precision 0.630 · Recall 0.761 · F1 0.690 · Accuracy 0.811 |
| Calibration | ECE على الـ test = 0.005 |
| Time-shift (تدريب 2015-16، اختبار 2017) | ROC-AUC = 0.792 |

**قالب الإجابة على أي سطر (30 ثانية):**
1. "السطر ده بيعمل..." (What)
2. "استخدمناه عشان..." (Why)
3. "وطلّع..." رقم أو شكل (Output)
4. "ده معناه..." (Interpretation)
5. "وفادنا في..." (Benefit)
6. "بس لازم ننتبه إن..." (Limitations)

**نصايح للشرح:**
- ابدأ بالفكرة وبعدين الكود. مثلاً: "إحنا مش عايزين الموديل يشوف حاجة مش هنعرفها وقت الحجز، عشان كده..."
- اربط كل قرار بالرقم اللي بيثبته (مش "حسّينا إنه أحسن").
- لو سألوك سؤال مش عارفه: "ده مش اللي اختبرناه في المشروع، بس اللي أعرفه إن..." وماتألفش رقم.
- اللي بتقوله في الحدود (Limitations) بيزوّد ثقتهم فيك، فمتخبّيهاش.

---

## 1. الـ Leakage (أهم نقطة في المشروع)

```python
LEAKAGE_COLUMNS = {
    "reservation_status": "final status (Canceled / Check-Out / No-Show) = the answer itself",
    "reservation_status_date": ..., "assigned_room_type": ..., "booking_changes": ..., "required_car_parking_spaces": ...,
}
```
*(الملف: `src/hotel_features.py`)*

- **What:** قايمة بـ 5 أعمدة بنستبعدها من الـ inputs، ومعاها سبب كل واحد.
- **Why:** الأعمدة دي بتتسجل بعد نتيجة الحجز أو أثناءها. `reservation_status` بيقول "Canceled" صراحة، فالموديل كان هيبقى "ذكي" بالغش. إحنا بنتنبأ وقت تأكيد الحجز، فمعانا بس اللي معروف في اللحظة دي.
- **Output:** الموديل اتدرّب من غيرها، وطلّع ROC-AUC = 0.883 على الـ test.
- **Interpretation:** الرقم 0.883 حقيقي ويعتمد عليه. لو كنا سبنا `reservation_status` كان الموديل هيقرا الإجابة نفسها، والنتيجة كانت هتطلع شبه كاملة ومزيّفة. (إحنا ما جربناش الموديل بيها، فما تقولش رقم محدد.)
- **Benefit:** الموديل بيشتغل في الواقع، لأن الـ app بيطلب نفس الحقول اللي بيعرفها الموظف.
- **Limitations:** القايمة دي حكم بشري من فهمنا للبيانات. ممكن يكون في عمود تاني متأخر ومشفناهوش (مثلاً `required_car_parking_spaces` اشتبهنا فيه من نمط: صفر إلغاء في 7,300+ حجز).

---

## 2. قراءة الملف والـ missing markers

```python
pd.read_csv(path, keep_default_na=False, na_values=["NULL", "NA", ""])
```

- **What:** بيقرأ الـ CSV ويعتبر "NULL" و"NA" والخانة الفاضية قيمة ناقصة (NaN).
- **Why:** في الملف ده "NULL" معناها agent/company مفيش، و"NA" معناها children مجهولة. `keep_default_na=False` عشان إحنا اللي نحدد القايمة بالظبط ونتحكم فيها بدل القايمة الافتراضية بتاعة pandas.
- **Output:** أعمدة agent وcompany وchildren فيها NaN حقيقي.
- **Interpretation:** NaN في agent معناها "الحجز مش عن طريق وكيل"، مش "بيانات ضايعة".
- **Benefit:** منعنا تحويل غلط للقيم، وبعدين عملنا `has_agent` و`has_company` من نفس الفكرة.
- **Limitations:** لو الملف الجديد فيه علامات ناقصة تانية هنحتاج نضيفها يدوي.

---

## 3. Data cleaning: `clean_bookings`

```python
df["meal"] = df["meal"].replace("Undefined", "SC")
df = df.drop_duplicates().reset_index(drop=True)
guests = df["adults"] + df["children"].fillna(0) + df["babies"]
df = df[guests > 0].reset_index(drop=True)
df.loc[mask, col] = np.nan          # adr < 0 أو > 1000، adults > 6، ...
```

- **What:** بتصلّح تسميات متضاربة، وتشيل الـ duplicates الكاملة، وتشيل الحجوزات اللي مفيهاش ضيف، وتحوّل القيم المستحيلة لـ NaN. وبترجّع كمان جدول log لكل خطوة.
- **Why:** مفيش booking ID، فالصف المتطابق في الـ 32 عمود بنعتبره تكرار. والقيمة المستحيلة (adr = 5400 أو -6.38) مش حقيقية، فبنمسح القيمة وبنسيب الصف.
- **Output:** 119,390 → 87,230 صف (31,994 duplicate شلناهم). وكل قيمة مستحيلة اتسجلت في `01_cleaning_log.csv`.
- **Interpretation:** القاعدة: **القيمة المستحيلة تبقى NaN، والصف يتشال بس لو كله باطل أو مكرر.** كده منخسرش بيانات سليمة.
- **Benefit:** تنضيف موثّق ومتكرر، ونفس الدالة بتشتغل في الـ notebook والـ app.
- **Limitations:** ممكن حجزين مختلفين تماماً بنفس الصفات يتشالوا كأنهم تكرار (مفيش ID يفرّق). وحدود الـ adr وadults اخترناها من الـ EDA، يعني قرار بشري.

---

## 4. Feature engineering: `add_features`

```python
X["total_nights"]   = X["stays_in_weekend_nights"] + X["stays_in_week_nights"]
X["adr_per_person"] = X["adr"] / X["total_guests"].where(X["total_guests"] > 0)
X["prev_cancel_rate"] = (X["previous_cancellations"] / hist.where(hist > 0)).fillna(0.0)
X["month_sin"] = np.sin(2 * np.pi * month_num / 12)
X["month_cos"] = np.cos(2 * np.pi * month_num / 12)
```

- **What:** بتبني features جديدة من الأعمدة الموجودة: مدة الإقامة، السعر للفرد، نسبة الإلغاءات السابقة، والشهر على دايرة.
- **Why:** `total_nights` و`total_guests` بدل أعمدة هي مجموعها بالظبط (يعني redundant، VIF لا نهائي). `month_sin/cos` عشان ديسمبر يبقى جنب يناير بدل ما يبقى رقم 12 بعيد عن 1. `prev_cancel_rate` أوضح من عدد الإلغاءات لوحده.
- **Output:** 10 features جديدة (جوا `NEW_FEATURES`)، منهم الشهر على دايرة (`month_sin` و`month_cos`)، يعني 11 عمود.
- **Interpretation:** لما قارنّا بيها وبدونها (5-fold CV): Logistic Regression اتحسن من 0.8047 لـ 0.8082، والـ Random Forest ما اتغيّرش (0.8711 مقابل 0.8706، داخل هامش الخطأ).
- **Benefit:** الـ features سهلة الشرح لموظف الفندق، وبتحسّن الموديلات الخطية.
- **Limitations:** الـ RF بيتعلم التركيبات دي لوحده، فالفايدة عنده شبه صفر. والدالة بتشتغل على صف واحد بس (row-wise) فمفيش leakage، لكن مفيش features من تاريخ الضيف الفعلي.

---

## 5. Preprocessing: `build_preprocessor`

```python
numeric     = Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
categorical = Pipeline([("impute", SimpleImputer(strategy="constant", fill_value="Missing")),
                        ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=100, sparse_output=False))])
```

- **What:** الأرقام: بنملّا الناقص بالـ median وبنعمل standardization. الفئات: الناقص بيبقى فئة "Missing"، وبنعمل one-hot، والفئات اللي أقل من 100 صف بتتجمّع في عمود "infrequent".
- **Why:** الـ median أقل تأثراً بالقيم الشاذة من المتوسط. الـ scaling مهم للـ Logistic وKNN. وفي حوالي 140 دولة قليلة جداً، فجمعناها عشان ما نعملش مئات الأعمدة.
- **Output:** DataFrame مفيهوش أي NaN بعد الـ imputation (اتأكدنا في NB 03).
- **Interpretation:** كل القيم اللي اتعلّمت (median, mean, std, فئات الـ one-hot) اتعلّمت من الـ train فقط.
- **Benefit:** مفيش data leakage من الـ test، وكمان لو في الـ app جت دولة جديدة، `infrequent_if_exist` بيحطها في عمود "infrequent" بدل ما الـ app يقع.
- **Limitations:** التجميع في "infrequent" بيخبي الفروق بين الدول النادرة. والـ median ثابت، فلو التوزيع اتغيّر مع الزمن الموديل مش بيتكيّف.

---

## 6. الـ Pipeline الكامل

```python
Pipeline([("features", FunctionTransformer(add_features, ...)),
          ("preprocess", build_preprocessor(feature_set)),
          ("model", clone(estimator))])
```

- **What:** سلسلة واحدة: أعمدة الحجز الخام ← features ← preprocessing ← الموديل.
- **Why:** عشان أي خطوة بتتعلم حاجة (median، scaling، encoding) تتعلمها جوه كل fold بس على بيانات التدريب، ومنفس الكود يشتغل وقت الـ prediction.
- **Output:** كائن واحد بنعمل له `.fit` و`.predict_proba`، ونحفظه في ملف واحد.
- **Interpretation:** اللي بيدخل الـ app هو حجز بالأعمدة الخام، والـ pipeline بيعمل كل حاجة بنفسه.
- **Benefit:** الـ app والـ notebook بيستخدموا نفس الكود (`hotel_features.py`)، فمفيش اختلاف بين التدريب والاستخدام.
- **Limitations:** لو عمود جديد اتضاف للبيانات لازم نعيد التدريب. و`FunctionTransformer` بيعتمد على كود في `src/`، فالملف المحفوظ مش شغّال من غير الملف ده.

---

## 7. تقسيم البيانات (Train / Test)

```python
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
```

- **What:** بيفصل 20% من الحجوزات كـ test ويحافظ على نسبة الإلغاء في الجزئين (stratify). `SEED = 42` عشان النتيجة تتكرر.
- **Why:** الـ test لازم يتفتح مرة واحدة في الآخر، عشان نعرف الأداء الحقيقي على بيانات الموديل ماشافهاش.
- **Output:** 69,784 للتدريب و17,446 للاختبار، ونسبة الإلغاء متقاربة في الاتنين.
- **Interpretation:** أي رقم على الـ train أو الـ CV بنقارن بيه موديلات، وأي رقم على الـ test بنقول به الأداء النهائي.
- **Benefit:** تقدير غير متحيّز، وقابل للتكرار.
- **Limitations:** التقسيم عشوائي، يعني نفس الفترة الزمنية في الاتنين، فهو أكثر تفاؤلاً من الواقع. عشان كده عملنا time-shift check (بند 17).

---

## 8. Cross-Validation

```python
FOLDS = list(StratifiedKFold(5, shuffle=True, random_state=SEED).split(X_train, y_train))
```

- **What:** بيقسم الـ train لـ 5 أجزاء: بنتدرب على 4 ونقيّم على 1، ونكرر 5 مرات.
- **Why:** عشان نقارن الموديلات بدقة من غير ما نلمس الـ test، ونعرف كمان قد إيه النتيجة مستقرة (الانحراف المعياري).
- **Output:** لكل موديل متوسط ± انحراف (مثلاً RF: 0.876 ± 0.001).
- **Interpretation:** انحراف صغير = النتيجة ثابتة وما اتعتمدتش على تقسيمة محظوظة.
- **Benefit:** اختيار موديل مبني على أدلة، وكل الموديلات اتقارنت على نفس الـ folds (مقارنة عادلة).
- **Limitations:** الـ CV بياخد وقت. والـ folds عشوائية مش زمنية، فمش بتكشف مشاكل التغيّر مع الزمن.

---

## 9. اختيار 3 موديلات مختلفة

```python
DEFAULTS = {'Logistic Regression': LogisticRegression(max_iter=2000, random_state=SEED),
            'KNN': KNeighborsClassifier(n_jobs=2),
            'Random Forest': RandomForestClassifier(n_jobs=2, random_state=SEED),
            'Dummy (prior)': DummyClassifier(strategy='prior')}
```

- **What:** 3 موديلات مختلفة جذرياً + موديل "غبي" للمقارنة.
- **Why:** Logistic = خطي وسهل التفسير. KNN = بيعتمد على التشابه. RF = مئات أشجار قرار بتتصوّت. والـ Dummy بيتوقع دايماً "مش هيتلغي" عشان نشوف هل الموديلات أحسن من التخمين الأعمى.
- **Output (default، validation ROC-AUC):** LR 0.808 · KNN 0.777 · RF 0.871 · Dummy 0.500.
- **Interpretation:** الـ RF أحسن بفرق واضح. لكن لاحظ إن الـ RF على الـ train طلع 1.000 (حفظ البيانات)، فده overfitting لازم نتحكم فيه بالـ tuning.
- **Benefit:** مقارنة عادلة (نفس الـ pipeline، نفس الـ folds) تبرّر اختيار الـ RF.
- **Limitations:** مجرّبناش موديلات تانية زي Gradient Boosting. وKNN بيخزّن كل الـ train (55,828 صف) وبطيء في التنبؤ.

---

## 10. Hyperparameter tuning

```python
X_tune, _, y_tune, _ = train_test_split(X_train, y_train, train_size=20000, stratify=y_train, random_state=SEED)
TUNE_CV = StratifiedKFold(3, shuffle=True, random_state=SEED)
'Random Forest': {'model__max_depth': [15, 25, None], 'model__min_samples_leaf': [1, 2, 5],
                  'model__max_features': ['sqrt', 0.3], 'model__class_weight': [None, 'balanced_subsample'], ...}
```

- **What:** بنجرّب إعدادات مختلفة لكل موديل على عينة 20,000 صف من الـ train بـ 3 folds، وبنختار الأحسن بالـ ROC-AUC (Grid للـ Logistic، Randomized للباقي).
- **Why:** العينة والـ 3 folds عشان الوقت. والـ tuning على الـ train بس، فالـ test فضل مقفول.
- **Output:** أحسن إعدادات الـ RF: `n_estimators=200, min_samples_leaf=2, max_features='sqrt', max_depth=None, class_weight='balanced_subsample'`.
- **Interpretation (default مقابل tuned، 5-fold):** LR 0.808→0.809 · KNN 0.777→0.825 · RF 0.871→0.876. التحسن الكبير كان في KNN، والـ RF اتحسّن حبة بس.
- **Benefit:** قرار الاختيار مبني على أدلة بدل تخمين.
- **Limitations:** الـ Randomized search مش بيجرّب كل التركيبات، فممكن يفوتنا إعداد أحسن. والـ tuning على عينة فممكن يتغيّر شوية على الـ train كله.

---

## 11. اختيار الموديل النهائي

```python
best = max(score, key=score.get)
se = tuned_res[best]['val_roc_auc'].std(ddof=1) / np.sqrt(5)
```

- **What:** بنختار الموديل ذو أعلى متوسط ROC-AUC على الـ validation، وبنحسب هل الباقيين جوه هامش الخطأ (1-SE).
- **Why:** عشان نتأكد إن الفرق حقيقي مش صدفة.
- **Output:** Random Forest، متوسط 0.876.
- **Interpretation:** مفيش موديل تاني جوه الـ 1-SE band، يعني الـ RF أحسن بفرق حقيقي.
- **Benefit:** تبرير إحصائي للاختيار، ومحفوظ في `models/selection.json`.
- **Limitations:** الـ ROC-AUC مش بيقول لوحده الأحسن للتشغيل (محتاج threshold وprecision/recall).

---

## 12. Out-of-fold predictions + Isotonic calibration

```python
oof = cross_val_predict(pipe, X_train, y_train, cv=StratifiedKFold(5, ...), method="predict_proba")[:, 1]
cal = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(oof, y_train.values)
```

- **What:** `cross_val_predict` بيدّي لكل صف في الـ train احتمال اتحسب من موديل ما شافش الصف ده. وبعدين الـ Isotonic Regression بيتعلم يحوّل الـ score الخام لاحتمال حقيقي.
- **Why:** الـ score اللي بيطلع من الـ RF مش احتمال حقيقي (نص الأشجار بتصوّت = مش 50% فعلاً). والـ PDF بيقول: لا تفترض إن الـ scores calibrated.
- **Output:** الـ ECE على الـ test = 0.005 (يعني المتوسط |المتوقع - الفعلي| نص في المية).
- **Interpretation:** لما الموديل يقول "40%"، فعلاً حوالي 40 من كل 100 حجز زيّه بيتلغوا.
- **Benefit:** نقدر نعرض للموظف "احتمال" يتصدّق، ونعتمد threshold منطقي.
- **Limitations:** الـ calibration اتعلّمت من الـ train، فلو التوزيع اتغيّر (سنة جديدة) الاحتمالات هتحتاج تتعاير تاني. وفي الـ time-shift الأداء نزل.

---

## 13. اختيار الـ Threshold

```python
pr, rc, th = precision_recall_curve(y_train, cal.predict(oof))
f1 = 2 * pr * rc / (pr + rc + 1e-12)
threshold = float(th[int(np.nanargmax(f1[:-1]))])
```

- **What:** بيجرّب كل الـ thresholds الممكنة على الـ OOF ويختار اللي بيدّي أعلى F1.
- **Why:** الـ 0.5 مش مناسب لأن الإلغاءات أقلية (27.5%). والاختيار على الـ train (OOF) مش على الـ test عشان الـ test ما يتلوّثش.
- **Output:** threshold = 0.357. عنده على الـ test: Precision 0.630 · Recall 0.761 · F1 0.690. (عند 0.5: Precision 0.722 · Recall 0.606 · F1 0.659.)
- **Interpretation:** من كل 100 حجز بنعلّم عليهم "خطر"، 63 فعلاً بيتلغوا. ومن كل 100 إلغاء حقيقي، بنمسك 76. الـ threshold أقل من 0.5 لأننا بنفضّل نمسك إلغاءات أكتر.
- **Benefit:** توازن بين التنبيه الزايد والإلغاءات اللي بتفوت.
- **Limitations:** الـ F1 بيوزّن Precision وRecall بالتساوي، لكن في الفندق ممكن تكلفة الإلغاء الفايت أعلى من تكلفة مكالمة زيادة. عشان كده الـ app فيه slider يغيّر الـ threshold.

---

## 14. تقييم الـ test مرة واحدة

```python
TEST_USED = []
def score_test_once(pipe):
    assert not TEST_USED, 'the test set may only be scored once'; TEST_USED.append(True)
```

- **What:** دالة بتحمي الـ test: لو حاولنا نحسب عليه مرتين الكود بيقف.
- **Why:** لو بصّينا على الـ test واحنا بنختار، النتيجة بتبقى متفائلة (data leakage بطريقة تانية).
- **Output:** ROC-AUC 0.883 · PR-AUC 0.743 · Brier 0.120 · Accuracy 0.811.
- **Interpretation:** الـ Dummy (دايماً "مش هيتلغي") accuracy = 0.725 وF1 = 0، فالموديل أحسن منه بوضوح. وفرق CV (0.876) عن test (0.883) صغير، يعني تقييمنا وقت الاختيار كان صادق ومش متفائل زيادة. (الـ RF نفسه بيحفظ الـ train، بس ده مش بيأثر على نتيجته على بيانات جديدة.)
- **Benefit:** رقم نهائي نصدّقه، ومعاه CI ‏(0.878 إلى 0.888).
- **Limitations:** ده تقدير على تقسيمة عشوائية واحدة من نفس الفترة. مش ضمان للأداء على فندق تاني أو سنة تانية.

---

## 15. Metrics: يعني إيه كل رقم

| Metric | تعريف | على الـ test |
|---|---|---|
| Accuracy | الصح ÷ الكل | 0.811 |
| Precision | من اللي قلنا عليهم "خطر"، كام فعلاً اتلغوا | 0.630 |
| Recall | من الإلغاءات الحقيقية، كام مسكنا | 0.761 |
| F1 | المتوسط التوافقي بين Precision وRecall | 0.690 |
| ROC-AUC | القدرة على ترتيب الإلغاء قبل غير الملغي (0.5 = تخمين) | 0.883 |
| PR-AUC | زي ROC لكن حساس للأقلية | 0.743 |
| Brier | متوسط مربع خطأ الاحتمال (أقل = أحسن) | 0.120 |
| ECE | متوسط الفرق بين الاحتمال والواقع | 0.005 |

- **تنبيه:** الـ Accuracy لوحدها مضللة هنا لأن "مفيش إلغاء" دايماً بيجيب 0.725. عشان كده ركّزنا على Recall وPrecision وROC-AUC.

---

## 16. Error analysis (تحليل الأخطاء)

```python
E['error'] = np.select([(E.y == 1) & (E.pred == 0), (E.y == 0) & (E.pred == 1)],
                       ['missed cancellation (FN)', 'false alarm (FP)'], 'correct')
```

- **What:** بنصنّف كل حجز في الـ test: صح، أو إلغاء فاتنا (FN)، أو إنذار كاذب (FP). وبنحسب الأداء حسب الفندق ونوع الضيف وlead time ونوع الإيداع وقناة الحجز.
- **Why:** الرقم الإجمالي ممكن يخبّي فئات الموديل ضعيف فيها.
- **Output:** جداول في `reports/tables/04_errors_by_*.csv`.
- **Interpretation:** بنشوف أي فئة بتكتر فيها الأخطاء، وبنقدّر نقول "الموديل أضعف في كذا".
- **Benefit:** صراحة عن نقاط الضعف، وده بيطلبه الـ PDF صراحة.
- **Limitations:** بعض الفئات صغيرة فالأرقام فيها غير ثابتة، وده تحليل وصفي مش اختبار إحصائي.

---

## 17. Time-shift check

```python
past, future = df['arrival_date_year'] <= 2016, df['arrival_date_year'] == 2017
tpipe = hf.build_pipeline(EST).fit(X[past], y[past])
```

- **What:** تجربة منفصلة: ندرّب على 2015-2016 (55,597 حجز) ونختبر على 2017 (31,633 حجز).
- **Why:** في الواقع الموديل بيشتغل على المستقبل، مش على خلطة عشوائية من نفس السنين.
- **Output:** ROC-AUC على 2017 = 0.792 (بدل 0.883 في التقسيم العشوائي).
- **Interpretation:** الأداء بينزل لما الزمن بيتغيّر، لأن نسبة الإلغاء زادت من 25% لـ 31.9%. الموديل لسه أحسن بكتير من التخمين لكن مش بنفس الدقة.
- **Benefit:** صراحة عن حدود الموديل، وبنوصي بإعادة التدريب بشكل دوري.
- **Limitations:** السنة الواحدة (2017) مش كفاية نعمّم منها، وده مش بيغيّر الموديل المختار.

---

## 18. SHAP: تفسير الموديل

```python
explainer = shap.TreeExplainer(rf)
sv = explainer.shap_values(feat, check_additivity=False)
grouped = pd.DataFrame(np.abs(sv1), columns=names).T.groupby(original).sum().T.mean().sort_values(ascending=False)
```

- **What:** SHAP بيحسب مساهمة كل feature في توقع كل حجز. وبنجمّع أعمدة الـ one-hot (country_PRT وcountry_ESP...) في اسمها الأصلي (country).
- **Why:** الـ PDF بيطلب global وlocal explanation. و`TreeExplainer` مصمّم للأشجار وبيدّي قيم دقيقة. وبنستخدم عينة 200 حجز عشان كل حجز بياخد ~2 ثانية.
- **Output (global، mean |SHAP|):** country 0.120 · lead_time 0.079 · market_segment 0.076 · total_of_special_requests 0.070 · customer_type 0.039.
- **Interpretation:** الموديل بيعتمد أكتر على دولة الضيف، وبعدين كل ما الحجز أبعد في الزمن، وقناة الحجز، وعدد الطلبات الخاصة. وكل حجز فردي بيطلع له شكل (local) يوضح إيه رفع أو خفّض خطره.
- **Benefit:** الموظف يفهم السبب، وإحنا نقدر نقارن مع منطق الفندق (lead time أطول = احتمال إلغاء أكبر، وده منطقي).
- **Limitations:** SHAP بيشرح الموديل مش الواقع (ارتباط مش سببية). واعتماده على country لازم ما يتحوّلش لتمييز بين الضيوف حسب جنسيتهم، وده مكتوب في README (القسم 6). والعينة 200 مش كل الـ test.

---

## 19. Permutation importance

```python
pi = permutation_importance(final, sub, y_test.loc[sub.index], scoring='roc_auc', n_repeats=3, random_state=SEED)
```

- **What:** بيخلط قيم عمود واحد عشوائياً ويقيس قد إيه الـ ROC-AUC نزل.
- **Why:** طريقة تانية مستقلة عن SHAP تتأكد إن نفس الـ features هي المهمة فعلاً.
- **Output:** جدول `04_permutation_importance.csv` على عينة 4,000 حجز.
- **Interpretation:** كل ما النزول أكبر، كل ما الـ feature أهم للأداء.
- **Benefit:** تأكيد مزدوج (SHAP + permutation) للنتيجة.
- **Limitations:** لو feature مرتبطة بغيرها الأهمية بتتقسم بينهم. وn_repeats=3 فقط، يعني فيه ضوضاء.

---

## 20. حفظ الموديل (joblib) والتأكد منه

```python
bundle = {'pipeline': final, 'calibrator': calibrator, 'threshold': THRESHOLD}
joblib.dump(bundle, MOD / 'hotel_cancel_model.joblib', compress=3)
assert np.allclose(hf.predict_risk(re, X_test.head(300)), p_test[:300])
```

- **What:** بيحفظ الـ pipeline كله + الـ calibrator + الـ threshold في ملف واحد، وبعدين بيرجّعه وبيتأكد إنه بيدّي نفس التوقعات.
- **Why:** لو حفظنا الموديل بس هنفقد الـ scaling والـ encoding والـ features.
- **Output:** `models/hotel_cancel_model.joblib`، وتأكيد "reloaded bundle reproduces the test predictions: True".
- **Interpretation:** اللي الـ app بيستخدمه هو نفس الموديل اللي قيّمناه.
- **Benefit:** deployment بسيط، وتوقعات قابلة للتكرار.
- **Limitations:** الملف مربوط بنسخة scikit-learn (1.9.1)، فلو نسختك مختلفة شغّل `python src/train_final_model.py`. وملفات joblib لازم تتحمّل من مصدر موثوق بس (فيها pickle).

---

## 21. الـ App: التحقق من المدخلات

```python
errors, warnings = hf.validate_booking(record, KNOWN_FOR_WARNINGS)
```

- **What:** بتفحص الحجز قبل التنبؤ: الحقول المطلوبة، الأنواع، النطاقات (مثلاً adults بين 0 و6)، وإن فيه ضيف واحد على الأقل، وإن الشهر اسم صحيح.
- **Why:** الـ PDF بيطلب رسائل خطأ واضحة بدل ما الـ app يقع. وبنفرّق بين Errors (بتمنع التنبؤ) وWarnings (بتظهر للمستخدم، زي فئة نادرة).
- **Output:** في الـ demo: 0 adults وسعر -5 اترفضوا برسالتين واضحتين.
- **Interpretation:** مفيش حجز غلط يوصل للموديل.
- **Benefit:** app ثابت وسهل الاستخدام، وبنفس القواعد في الـ batch.
- **Limitations:** النطاقات مأخوذة من البيانات، فبتمنع قيم نادرة لكن حقيقية. ومبتتحققش من الاتساق الكامل (مثلاً نوع غرفة مع عدد ضيوف).

---

## 22. الـ App: التنبؤ والـ threshold

```python
risk = float(hf.predict_risk(bundle, frame)[0])
high = risk >= threshold
```

- **What:** بيحسب احتمال الإلغاء (بعد الـ calibration) ويقارنه بالـ threshold اللي الموظف يقدر يغيّره بالـ slider.
- **Why:** الموظف هو اللي يقرر مدى حساسية التنبيه، حسب تكلفة الإلغاء عنده.
- **Output:** مثلاً حوالي 54% إلى 60% (HIGH RISK) لحجز أون لاين بدون طلبات خاصة، و6% (Low) لضيف متكرر عنده 3 طلبات خاصة وإقامتين قبل كده.
- **ملحوظة:** الفورم بياخد تاريخ النهارده كتاريخ الحجز والوصول بعد 60 يوم، فشهر الوصول بيتغير، والرقم بيتغير معاه شوية. في الديمو الجديد طلع 60%. لو المعيد جرّب ولقى رقم مختلف، ده السبب.
- **Interpretation:** الرقم احتمال معاير، مش أمر. وHIGH معناها "فيه سبب نتابع الحجز ده".
- **Benefit:** أداة دعم قرار وليست قرار آلي، مع شرح SHAP لكل حجز.
- **Limitations:** مش مسموح نستخدمه في رفض حجز أو معاملة ضيف بشكل مختلف. وده مكتوب في الـ README.

---

## 23. الـ App: الـ Batch (رفع CSV)

```python
up = st.file_uploader("CSV file", type="csv")
st.download_button("Download results", out.to_csv(index=False).encode(), "risk_scores.csv", "text/csv")
```

- **What:** بيقرأ ملف حجوزات، بيتحقق من كل صف، بيحسب الخطر للصحيح، وبيعلّم الغلط بسببه، وبيسمح بتحميل النتيجة.
- **Why:** الموظف عادةً عنده قايمة حجوزات مش حجز واحد.
- **Output:** مع `sample_bookings.csv`: 2 high-risk و18 low-risk و2 invalid rows.
- **Interpretation:** الصفوف الغلط مش بتوقّف الباقي، وبتظهر برسالة السبب.
- **Benefit:** استخدام عملي، ونفس منطق التحقق والتنبؤ بتاع الحجز الواحد.
- **Limitations:** الملفات الكبيرة جداً هتبطّأ الـ app، ومفيش حفظ للنتائج بين الجلسات.

---

## 24. أسئلة فخ ممكن تتسأل

| السؤال | الإجابة المختصرة |
|---|---|
| ليه الـ accuracy 0.811 أقل من 0.827 عند threshold 0.5؟ | لأننا غيّرنا الـ threshold لصالح الـ Recall (0.606 ← 0.761). بنضحّي بشوية دقة عشان نمسك إلغاءات أكتر. |
| الـ ROC-AUC 0.883 معناه 88.3% صح؟ | لا. معناه إن لو اخترنا حجز ملغي وحجز غير ملغي عشوائياً، الموديل بيدّي الملغي خطر أعلى في 88.3% من الحالات. |
| ليه الـ RF طلع 1.000 على الـ train؟ | لأنه بيحفظ البيانات (أشجار عميقة). المهم الـ validation (0.871 وبعد tuning 0.876). |
| ليه استخدمتوا الـ test مرة واحدة؟ | عشان الرقم النهائي ما يتأثرش باختياراتنا، وعملنا assert في الكود يمنع التكرار. |
| الـ features الجديدة حسّنت الـ RF؟ | لا (0.8711 مقابل 0.8706). حسّنت الـ Logistic حبة، واحتفظنا بيها عشان سهلة الشرح. |
| ليه مفيش SMOTE أو balancing للبيانات؟ | الأقلية 27.5% مش نادرة جداً. استخدمنا `class_weight='balanced_subsample'` وthreshold بدل ما نولّد بيانات. |
| الـ SHAP بيثبت إن الدولة بتسبب الإلغاء؟ | لا. بيشرح اعتماد الموديل مش السببية، وممنوع نستخدمه للتمييز بين الضيوف. |
| إيه أكبر ضعف في المشروع؟ | فندقين في البرتغال بس، وبيانات 2015-2017، وفي time-shift الأداء نزل لـ 0.792. محتاج إعادة تدريب لأي فندق أو فترة جديدة. |
| إيه اللي تحسّنوه لو معاكم وقت؟ | بيانات أحدث من فنادق تانية، وتجربة Gradient Boosting، وتقدير تكلفة حقيقية للإلغاء عشان نختار threshold بالفلوس، ومراقبة الـ drift. |
| ليه Streamlit؟ | الـ PDF بيطلبه، وبيخلّينا نبني واجهة بالـ Python بس ونشغّلها محلي بأمر واحد. |

---

## 25. خريطة سريعة: السؤال ← الملف

| لو سألوك عن | افتح |
|---|---|
| أي جزء في المشروع (كله في ملف واحد بالترتيب) | `notebooks/00_Full_Project.ipynb` |
| التنضيف والـ leakage والـ features والـ pipeline | `src/hotel_features.py` |
| التقسيم والـ CV والمقارنة والـ tuning | `notebooks/03_Preprocessing_and_Modeling.ipynb` |
| الـ test والـ calibration والـ SHAP | `notebooks/04_Evaluation_Reliability_XAI.ipynb` |
| إعادة بناء الموديل | `src/train_final_model.py` |
| الـ app | `app/app.py` |
| البونص (log1p وpairplot وPCA وتقرير تلقائي) | `notebooks/02b_EDA_Bonus.ipynb` |
| الـ features | `docs/FEATURES.md` |
| أي متطلب في الـ PDF | `docs/REQUIREMENTS_CHECKLIST.md` |
