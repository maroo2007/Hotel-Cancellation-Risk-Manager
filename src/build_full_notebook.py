"""Build notebooks/00_Full_Project.ipynb: the five project notebooks joined in order, for the discussion.

Run from the project root:   python src/build_full_notebook.py
Sections follow the requirements (01 to 08). The cells and their saved outputs are copied from the
five notebooks, so the combined notebook opens with every chart and table already shown.
Re-run this script after editing any of the five notebooks.
"""
import base64
import copy
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks"
OUT = NB / "00_Full_Project.ipynb"
SHOTS = ROOT / "docs" / "screenshots"
THRESHOLD = json.load(open(ROOT / "models" / "model_metadata.json"))["threshold"]

SECTIONS = [
    ("s01", "01 · Problem Definition & Data Understanding", "01_Problem_Data_Understanding_Cleaning"),
    ("s02", "02 · Data Cleaning", "01_Problem_Data_Understanding_Cleaning"),
    ("s03", "03 · Exploratory Data Analysis (EDA)", "02_EDA"),
    ("s03e", "03.E · Optional EDA items (bonus)", "02b_EDA_Bonus"),
    ("s04", "04 · Data Preprocessing", "03_Preprocessing_and_Modeling"),
    ("s05", "05 · Build & Train Models", "03_Preprocessing_and_Modeling"),
    ("s06", "06 · Evaluation, Error Analysis & Reliability", "04_Evaluation_Reliability_XAI"),
    ("s07", "07 · Explainable AI (XAI)", "04_Evaluation_Reliability_XAI"),
    ("s08", "08 · Application & Deployment", "04_Evaluation_Reliability_XAI + app/"),
]


def load(name):
    return json.load(open(NB / f"{name}.ipynb", encoding="utf-8"))


def src(cell):
    return "".join(cell["source"])


def md(text, attachments=None):
    cell = {"cell_type": "markdown", "metadata": {}, "source": text}
    if attachments:
        cell["attachments"] = attachments
    return cell


def with_source(cell, text):
    c = copy.deepcopy(cell)
    c["source"] = text
    c.pop("id", None)
    return c


def strip_title(text):
    """Remove the per-notebook title lines; keep the rest of the intro."""
    keep = [l for l in text.split("\n")
            if not l.startswith("# Hotel Cancellation Risk Manager")
            and not re.match(r"## Notebook 0\d", l)
            and not re.match(r"\*(Project idea|Requirements sections)", l)
            and not l.startswith("# 02b ·")]
    return "\n".join(keep).strip()


def anchor(sid, title, note=""):
    extra = f"\n\n*{note}*" if note else ""
    return md(f'<a id="{sid}"></a>\n\n# {title}{extra}')


def demote(text):
    """One heading level down (# -> ##), so the requirement sections stay the only top level."""
    return "\n".join(("#" + l) if re.match(r"#{1,5} ", l) else l for l in text.split("\n"))


def picture(name, width=900):
    data = base64.b64encode((SHOTS / name).read_bytes()).decode()
    alt = name.replace(".png", "").replace("_", " ")
    return f"![{alt}](attachment:{name})", {name: {"image/png": data}}


cells = []
# ---------------------------------------------------------------- title and contents
toc = "\n".join(f"{i + 1}. [{t}](#{sid})" for i, (sid, t, _) in enumerate(SECTIONS))
cells.append(md(f"""# Hotel Cancellation Risk Manager: the full project in one notebook

*Project idea #36 (Travel & Hospitality) · for the discussion*

This notebook joins the five project notebooks in order, so every requirement can be shown from one place.
Each section below has the same number and name as the requirements document.
Every code line has a short comment that says what it does.

**All outputs are already saved**, so charts and tables show as soon as you open the file.
Running everything again takes about 20 minutes (most of it is tuning in 05 and SHAP in 07).

| Section | Comes from |
|---|---|
""" + "\n".join(f"| [{t}](#{sid}) | `notebooks/{n}.ipynb` |" if not n.endswith("app/") else f"| [{t}](#{sid}) | Notebook 04 (saving) + `app/app.py`, `app/game/game.html` |"
                for sid, t, n in SECTIONS) + f"""

## Contents
{toc}

The five original notebooks stay in `notebooks/` unchanged in content (01 → 02 → 02b → 03 → 04).
This file is rebuilt from them with `python src/build_full_notebook.py`."""))

# ---------------------------------------------------------------- 01 + 02 (Notebook 01)
nb = load("01_Problem_Data_Understanding_Cleaning")
for i, c in enumerate(nb["cells"]):
    t = src(c)
    if i == 0:
        rest = strip_title(t)
        cells.append(anchor("s01", SECTIONS[0][1], "from notebooks/01_Problem_Data_Understanding_Cleaning.ipynb"))
        if rest:
            cells.append(with_source(c, "## Where each requirement is answered\n" + rest))
        continue
    if c["cell_type"] == "markdown":
        if t.startswith("# 01 ·"):
            t = "##" + t.split("\n", 1)[0][1:].replace("01 · Problem Definition", "01.0 Problem definition") + ("\n" + t.split("\n", 1)[1] if "\n" in t else "")
            cells.append(with_source(c, t))
            continue
        if t.startswith("# 02 ·"):
            cells.append(anchor("s02", SECTIONS[1][1]))
            body = t.split("\n", 1)[1] if "\n" in t else ""
            if body.strip():
                cells.append(with_source(c, body))
            continue
        t = t.replace("## Summary of Notebook 01", "## Summary of sections 01 and 02")
        cells.append(with_source(c, t))
    else:
        cells.append(with_source(c, t))

# ---------------------------------------------------------------- 03 (Notebook 02)
nb = load("02_EDA")
cells.append(anchor("s03", SECTIONS[2][1], "from notebooks/02_EDA.ipynb"))
for i, c in enumerate(nb["cells"]):
    t = src(c)
    if i == 0:
        rest = strip_title(t)
        if rest:
            cells.append(with_source(c, rest))
        continue
    if c["cell_type"] == "code" and i == 1:
        cells.append(md("**Setup for this part:** load the libraries and the cleaned data from section 02."))
    cells.append(with_source(c, demote(t) if c["cell_type"] == "markdown" else t))

# ---------------------------------------------------------------- 03.E (Notebook 02b)
nb = load("02b_EDA_Bonus")
cells.append(md(f'<a id="s03e"></a>\n\n## {SECTIONS[3][1]}\n\n*from notebooks/02b_EDA_Bonus.ipynb*'))
for i, c in enumerate(nb["cells"]):
    t = src(c)
    if i == 0:
        rest = strip_title(t)
        if rest:
            cells.append(with_source(c, rest))
        continue
    if c["cell_type"] == "markdown":
        t = demote(t)
        for a, b in [("### 03.A · ", "### 03.E.1 · "), ("### 03.C · Pairplot", "### 03.E.2 · Pairplot"),
                     ("### 03.C · PCA", "### 03.E.3 · PCA"), ("### 03.D · ", "### 03.E.4 · ")]:
            t = t.replace(a, b)
    cells.append(with_source(c, t))

# ---------------------------------------------------------------- 04 + 05 (Notebook 03)
nb = load("03_Preprocessing_and_Modeling")
cells.append(anchor("s04", SECTIONS[4][1], "from notebooks/03_Preprocessing_and_Modeling.ipynb"))
for i, c in enumerate(nb["cells"]):
    t = src(c)
    if i == 0:
        rest = strip_title(t)
        if rest:
            cells.append(with_source(c, "### Rules followed in sections 04 and 05\n" + rest))
        continue
    if c["cell_type"] == "markdown" and t.startswith("# 04 ·"):
        body = t.split("\n", 1)[1] if "\n" in t else ""
        if body.strip():
            cells.append(with_source(c, body))
        continue
    if c["cell_type"] == "markdown" and t.startswith("# 05 ·"):
        cells.append(anchor("s05", SECTIONS[5][1]))
        body = t.split("\n", 1)[1] if "\n" in t else ""
        if body.strip():
            cells.append(with_source(c, body))
        continue
    cells.append(with_source(c, t.replace("### Summary of Notebook 03", "### Summary of sections 04 and 05")))

# ---------------------------------------------------------------- 06 + 07 + 08.1 (Notebook 04)
nb = load("04_Evaluation_Reliability_XAI")
renum = {"## 1. ": "## 06.1 ", "## 2. ": "## 06.2 ", "## 3. ": "## 06.3 ", "## 4. ": "## 06.4 ", "## 5. ": "## 06.5 ",
         "## SHAP — global behaviour": "## 07.1 SHAP — global behaviour",
         "## Second global method": "## 07.2 Second global method",
         "## SHAP — local behaviour": "## 07.3 SHAP — local behaviour",
         "## Bias, fairness": "## 07.4 Bias, fairness",
         "## Do the explanations match": "## 07.5 Do the explanations match",
         "## 6. Save the complete fitted model": "## 08.1 Save the complete fitted model",
         "## Summary of Notebook 04": "## Summary of sections 06, 07 and the saved model"}


def renumber(t):
    for a, b in renum.items():
        t = t.replace(a, b)
    return t


all04 = nb["cells"]
save_idx = next(i for i, c in enumerate(all04) if src(c).startswith("## 6. Save"))
bias_idx = next(i for i, c in enumerate(all04) if src(c).startswith("## Bias, fairness"))
summary_idx = next(i for i, c in enumerate(all04) if src(c).startswith("## Summary of Notebook 04"))
# bias + domain comparison (markdown only) are part of XAI, so they move before the saving cells
order = list(range(0, save_idx)) + list(range(bias_idx, summary_idx)) + list(range(save_idx, bias_idx))
assert all(all04[i]["cell_type"] == "markdown" for i in range(bias_idx, summary_idx))

cells.append(anchor("s06", SECTIONS[6][1], "from notebooks/04_Evaluation_Reliability_XAI.ipynb"))
for i in order:
    c = all04[i]
    t = src(c)
    if i == 0:
        rest = strip_title(t)
        if rest:
            cells.append(with_source(c, "### " + rest))
        continue
    if i == save_idx:
        cells.append(anchor("s08", SECTIONS[8][1], "08.1 comes from Notebook 04; 08.2 to 08.4 describe app/app.py"))
    if c["cell_type"] == "markdown" and t.startswith("# 07 ·"):
        cells.append(anchor("s07", SECTIONS[7][1]))
        body = t.split("\n", 1)[1] if "\n" in t else ""
        cells.append(with_source(c, renumber(body)))
        continue
    cells.append(with_source(c, renumber(t) if c["cell_type"] == "markdown" else t))

# ---------------------------------------------------------------- 08.2 – 08.4 (the app)
img_form, att_form = picture("app_form.png")
img_res, att_res = picture("app_result.png")
cells.append(md(f"""## 08.2 The Streamlit app (`app/app.py`)

The app loads the bundle saved in 08.1 and never re-trains. It has four tabs:

| Tab | What it does |
|---|---|
| **Single booking** | a form with the booking fields; checks the input, then shows the cancellation probability, HIGH / low risk against the threshold, and the top SHAP reasons in plain English |
| **Batch (CSV upload)** | upload many bookings; each row is checked, valid rows are scored, invalid rows get a clear message; results can be downloaded |
| **About the model** | test metrics, the leakage columns left out, and the limitations |
| **Beat the AI** | a game: you and the model guess the same real test bookings (see 08.3) |

**Input checks (`hf.validate_booking`)** stop impossible bookings (for example 0 guests or a negative price)
with a friendly message, and warn about values the model has rarely seen (for example an unknown country).

**The threshold** in the sidebar starts at {THRESHOLD:.3f} (the value chosen in 06.2). Moving it trades recall against false alarms.

{img_form}

{img_res}""", {**att_form, **att_res}))

cells.append(md("The cell below does what the **Batch** tab does, on the example file `data/sample/sample_bookings.csv`: check every row, score the valid ones, and explain the rejected ones."))
cells.append({"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": """# Read the saved model's description (threshold, known categories)
meta = json.load(open(MOD / 'model_metadata.json'))
# Known values per text column; for country, only the countries the model knows well
known = dict(meta['known_categories']); known['country'] = meta['frequent_countries']
# The example CSV that the Batch tab offers
batch = pd.read_csv(ROOT / 'data' / 'sample' / 'sample_bookings.csv')
# Results for every row will be collected here
rows = []
# Go through the uploaded bookings one by one
for i, rec in batch.iterrows():
    # Turn the row into a plain dictionary; empty cells become None
    rec = {k: (None if pd.isna(v) else v) for k, v in rec.items()}
    # Check the booking: errors stop it, warnings are only shown
    errors, warns = hf.validate_booking(rec, known)
    # A rejected row: keep the reason, no score
    if errors:
        rows.append({'row': i + 1, 'risk': None, 'decision': 'REJECTED', 'message': '; '.join(errors)})
        # go to the next row
        continue
    # A valid row: score it with the saved bundle (pipeline + calibrator)
    risk = float(hf.predict_risk(re, hf.record_to_frame(rec))[0])
    # HIGH if the risk is at or above the threshold, low otherwise; keep any warning
    rows.append({'row': i + 1, 'risk': round(risk, 3), 'decision': 'HIGH' if risk >= meta['threshold'] else 'low', 'message': '; '.join(warns)})
# Show the results table (same columns as the app's download)
out = pd.DataFrame(rows)
# Count how many rows are HIGH, low and rejected
print(out['decision'].value_counts().to_dict())
# Show the table
out"""})

img_g1, att_g1 = picture("game_guess.png", 820)
img_g2, att_g2 = picture("game_reveal.png", 820)
img_g3, att_g3 = picture("game_final.png", 820)
cells.append(md(f"""## 08.3 Extra: the "Beat the AI" game (`app/game/game.html`)

A tab where the player competes with the model on **real test bookings** the model never saw while it was trained.

* **Data:** `src/make_game_pool.py` takes 150 cancelled and 150 kept bookings from the same untouched test split
  (random_state 42), with the model's calibrated probability and its top SHAP reasons, and saves them to
  `data/game/game_pool.json`. 75 of them are marked hard (the model got them wrong, or the risk is close to the threshold).
* **Round:** the player reads the booking card and chooses "They'll show up" or "They'll cancel". The AI's answer is sealed
  in an envelope; it says cancel when the risk is at or above the sidebar threshold.
* **Reveal:** the envelope opens, the real outcome is stamped on the card, and the SHAP reasons explain the AI's call.
* **End:** the final score, every round in a table, and the round where the player beat the AI (or the AI beat the player).
* **Offline:** the fonts are inside the project and the sounds are made in the browser, so it works with no internet.

{img_g1}

{img_g2}

{img_g3}""", {**att_g1, **att_g2, **att_g3}))

cells.append(md("""## 08.4 How to run the app

```
pip install -r requirements.txt
streamlit run app/app.py
```
The browser opens at `http://localhost:8501`. On Windows you can also double-click `RUN_APP.bat` in the project folder.
`src/predict.py` (run in 08.1) is the quick check that the saved model works without the browser."""))

# the notebook summary goes last
cells.append(with_source(all04[summary_idx], renumber(src(all04[summary_idx]))))

# ---------------------------------------------------------------- save
for c in cells:
    if isinstance(c["source"], str):
        lines = c["source"].split("\n")
        c["source"] = [l + "\n" for l in lines[:-1]] + [lines[-1]]
    if c["cell_type"] == "code":
        c.setdefault("outputs", [])
        c.setdefault("execution_count", None)
for k, c in enumerate(cells):
    c["id"] = f"full-{k:03d}"

base = load("01_Problem_Data_Understanding_Cleaning")
out = {"cells": cells, "metadata": base["metadata"], "nbformat": 4, "nbformat_minor": max(base.get("nbformat_minor", 5), 5)}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(OUT, "a", encoding="utf-8").write("\n")
n_code = sum(c["cell_type"] == "code" for c in cells)
print(f"wrote {OUT.relative_to(ROOT)}: {len(cells)} cells ({n_code} code)")
