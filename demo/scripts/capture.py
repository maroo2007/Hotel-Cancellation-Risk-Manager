"""Capture real states of the running Streamlit app at 2x for the demo composition."""
import json, time
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path("/home/claude/hcrm_demo/brag-output/work/shots"); OUT.mkdir(parents=True, exist_ok=True)
URL = "http://localhost:8501"
W, H = 1600, 2700
HIDE = '[data-testid="stToolbar"],[data-testid="stStatusWidget"],[data-testid="stDecoration"],[data-testid="stHeader"]{display:none!important} *{caret-color:transparent!important}'
boxes = {}

def bb(page, loc, name):
    try:
        b = loc.first.bounding_box(timeout=5000)
    except Exception as e:
        print("WARN no box", name); return
    boxes.setdefault(cur_state, {})[name] = [round(b["x"], 1), round(b["y"], 1), round(b["width"], 1), round(b["height"], 1)]

def settle(page, ms=900):
    page.wait_for_timeout(ms)
    page.evaluate("document.fonts.ready")
    page.wait_for_function("() => !document.querySelector('[data-testid=stSpinner]')", timeout=60000)
    page.wait_for_function("() => { const a=document.querySelector('[data-testid=stApp]'); return a && a.getAttribute('data-test-script-state')==='notRunning'; }", timeout=90000)
    page.wait_for_function("() => [...document.querySelectorAll('img')].every(i=>i.complete && i.naturalWidth>0)", timeout=60000)
    page.wait_for_timeout(1200)

def shot(page, name):
    global cur_state
    cur_state = name
    page.mouse.move(5, 5)
    page.wait_for_timeout(250)
    page.screenshot(path=str(OUT / f"{name}.png"))

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
    pg = ctx.new_page()
    pg.goto(URL)
    est = pg.get_by_role("button", name="Estimate cancellation risk")
    est.wait_for(timeout=90000)
    pg.add_style_tag(content=HIDE)
    settle(pg, 2500)
    form = pg.locator('[data-testid="stForm"]')

    def page_click_neutral():
        pg.mouse.click(1580, 300)

    def field(label):
        return pg.get_by_label(label, exact=True)

    def set_num(label, val):
        el = field(label).first
        el.click(); el.press("Control+A"); el.type(str(val)); el.evaluate("e=>e.blur()")
        page_click_neutral()
        settle(pg, 700)

    # ---- A0 default form
    shot(pg, "A0_form")
    for n, l in [("hero", pg.locator(".hero")), ("form", form), ("est", est), ("tabs", pg.locator('[role="tablist"]')),
                 ("sidebar", pg.locator('[data-testid="stSidebar"]'))]:
        bb(pg, l, n)
    for lab in ["Market segment", "Deposit type", "Special requests", "Guest country (ISO-3)", "Adults", "Price per night (€)",
                "Previous completed stays", "Booking date", "Arrival date"]:
        bb(pg, field(lab), lab)
    bb(pg, form.get_by_text("Repeat guest", exact=True), "Repeat guest")
    # ---- A1 result
    est.click(); pg.locator(".keycard").wait_for(timeout=90000); settle(pg, 2500)
    shot(pg, "A1_result")
    for n, l in [("metric", pg.locator('[data-testid="stMetric"]')), ("keycard", pg.locator(".keycard")),
                 ("shap", pg.locator('[data-testid="stImage"], [data-testid="stImageContainer"], img').last),
                 ("words", pg.get_by_text("In plain words:")), ("form", form), ("est", est),
                 ("progress", pg.locator('[data-testid="stProgress"]'))]:
        bb(pg, l, n)
    a_metric = pg.locator('[data-testid="stMetricValue"]').inner_text()
    # ---- Case B
    form.get_by_text("Repeat guest", exact=True).click(); settle(pg, 700)
    shot(pg, "B1_repeat")
    set_num("Special requests", 3); shot(pg, "B2_requests")
    set_num("Previous completed stays", 2); shot(pg, "B3_prev")
    est.click()
    pg.wait_for_function("p=>{const e=document.querySelector('[data-testid=stMetricValue]');return e&&e.innerText!==p}", arg=a_metric, timeout=90000)
    settle(pg, 1500)
    shot(pg, "B4_result")
    for n, l in [("metric", pg.locator('[data-testid="stMetric"]')), ("keycard", pg.locator(".keycard")),
                 ("shap", pg.locator('img').last), ("words", pg.get_by_text("In plain words:")), ("est", est)]:
        bb(pg, l, n)
    for lab in ["Special requests", "Previous completed stays", "Adults", "Price per night (€)"]:
        bb(pg, field(lab), lab)
    bb(pg, form.get_by_text("Repeat guest", exact=True), "Repeat guest")
    b_metric = pg.locator('[data-testid="stMetricValue"]').inner_text()
    # ---- Errors
    set_num("Adults", 0); shot(pg, "E1_adults")
    set_num("Price per night (€)", -5); shot(pg, "E2_price")
    est.click(); pg.get_by_text("Please fix the following").wait_for(timeout=90000); settle(pg, 1200)
    shot(pg, "E3_error")
    bb(pg, pg.locator('[data-testid="stAlert"]'), "error")
    bb(pg, est, "est")
    for lab in ["Adults", "Price per night (€)"]:
        bb(pg, field(lab), lab)
    # ---- Batch
    pg.get_by_role("tab", name="Batch (CSV upload)").click(); settle(pg, 1500)
    shot(pg, "T0_batch")
    bb(pg, pg.locator('[data-testid="stFileUploaderDropzone"]'), "dropzone")
    bb(pg, pg.get_by_role("tab", name="Batch (CSV upload)"), "tab")
    pg.locator('input[type=file]').set_input_files("/home/claude/hcrm_demo/data/sample/sample_bookings.csv")
    pg.get_by_text("high-risk").first.wait_for(timeout=90000); settle(pg, 2500)
    shot(pg, "T1_table")
    bb(pg, pg.get_by_text("high-risk").first, "summary")
    bb(pg, pg.locator('[data-testid="stDataFrame"]'), "table")
    bb(pg, pg.locator('[data-testid="stFileUploaderDropzone"]'), "dropzone")
    summary = pg.get_by_text("high-risk").first.inner_text()
    # ---- About
    pg.get_by_role("tab", name="About the model").click(); settle(pg, 1500)
    shot(pg, "Ab_about")
    bb(pg, pg.get_by_role("tab", name="About the model"), "tab")
    bb(pg, pg.get_by_text("Not used (would leak the answer)"), "leak_h")
    bb(pg, pg.locator('[data-testid="stTable"]'), "leak_table")
    bb(pg, pg.get_by_text("Limitations", exact=True), "lim_h")
    doc_h = pg.evaluate("document.querySelector('[data-testid=stMain]') ? document.querySelector('[data-testid=stMain]').scrollHeight : document.body.scrollHeight")
    json.dump({"boxes": boxes, "a_metric": a_metric, "b_metric": b_metric, "summary": summary, "doc_h": doc_h, "viewport": [W, H]},
              open(OUT / "boxes.json", "w"), indent=1)
    print(a_metric, b_metric, summary, doc_h)
    ctx.close(); b.close()
