"""Build the one-page field note "Where Saudi HR software breaks" (A4 PDF + PNG preview).

Everything on the page is measured, not typed:
  * the staircase chart is drawn from the real `app/rules.py` (the fixed build), and the drawing is
    asserted against that code before it is written;
  * the "v1.0 paid" figures come from running the code at git tag `v1.0-baseline`;
  * the headline numbers come from results/metrics.json and docs/defects.json.

Run from the project folder:  python tools/build_field_note.py
Needs: pip install segno playwright   (Microsoft Edge is used for printing)
Output: docs/field-note/where-saudi-hr-software-breaks.{html,pdf,png}
"""
import json
import subprocess
import sys
import types
from datetime import date
from pathlib import Path

import segno
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app import rules as fixed  # noqa: E402  (the fixed build, v1.1)

OUT = ROOT / "docs" / "field-note"
OUT.mkdir(parents=True, exist_ok=True)
NAME = "where-saudi-hr-software-breaks"
REPO_URL = "https://github.com/MohammadKaleaji/saudi-hr-qa-case-study"

METRICS = json.loads((ROOT / "results" / "metrics.json").read_text(encoding="utf-8"))
DEFECTS = {d["id"] for d in json.loads((ROOT / "docs" / "defects.json").read_text(encoding="utf-8"))}
CHECKS, N_DEFECTS = METRICS["final"]["total"], METRICS["defects_total"]
for bug in ("BUG-001", "BUG-002", "BUG-003", "BUG-004", "BUG-005", "BUG-008", "BUG-011", "BUG-012",
            "BUG-013", "BUG-014", "BUG-016", "BUG-017", "BUG-018", "BUG-022", "BUG-023", "BUG-026"):
    assert bug in DEFECTS, bug  # every defect cited on the page exists in the log

# ----------------------------------------------------------------------------- measure the code
src = subprocess.run(["git", "show", "v1.0-baseline:app/rules.py"], cwd=ROOT, capture_output=True,
                     text=True, encoding="utf-8", check=True).stdout
old = types.ModuleType("rules_v1_0")
exec(src, old.__dict__)  # the original, unfixed rules

WAGE = 10_000
HIRE, FIFTH = date(2021, 1, 1), date(2026, 1, 1)  # exactly five years (1,826 days: one leap day)
old_5y = old.eos_award(old.years_of_service(HIRE, FIFTH), WAGE, "resignation")
new_5y = fixed.eos_award(fixed.years_of_service(HIRE, FIFTH), WAGE, "resignation")
old_3y = old.eos_award(old.years_of_service(date(2019, 3, 1), date(2022, 3, 1)), WAGE, "termination")
new_3y = fixed.eos_award(fixed.years_of_service(date(2019, 3, 1), date(2022, 3, 1)), WAGE, "termination")
leave_old = old.ANNUAL_LEAVE_ENTITLEMENT
leave_before = fixed.annual_leave_entitlement(HIRE, date(2025, 12, 31))
leave_on = fixed.annual_leave_entitlement(HIRE, FIFTH)
assert (old_5y, new_5y) == (16684.93, 8333.33), (old_5y, new_5y)
assert (old_3y, new_3y) == (15013.7, 15000.0), (old_3y, new_3y)
assert (leave_old, leave_before, leave_on) == (21, 21, 30)


def share(years):
    """Share of the full award that a resignation pays, from the real code."""
    full = fixed.eos_award(years, WAGE, "termination")
    return fixed.eos_award(years, WAGE, "resignation") / full if full else 0.0


# The tiers drawn on the chart: (from, to, share, includes_start, includes_end). Check each against the code.
TIERS = [(0, 2, 0, True, False), (2, 5, 1 / 3, True, True), (5, 10, 2 / 3, False, False), (10, 12, 1, True, True)]
for a, b, s, inc_a, inc_b in TIERS:
    for y in (a + 0.01, (a + b) / 2, b - 0.01):
        assert abs(share(y) - s) < 1e-3, (y, share(y), s)
    if inc_a:
        assert abs(share(a) - s) < 1e-3, ("start", a)
    if inc_b:
        assert abs(share(b) - s) < 1e-3, ("end", b)
    if not inc_b:
        assert abs(share(b) - s) > 1e-3 or b == 12, ("end belongs to next tier", b)


def sar(x):
    return f"{x:,.2f}"


# ----------------------------------------------------------------------------- the chart (inline SVG)
INK, INK2, MUTED, RULE, BLUE, ORANGE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#1c5cab", "#eb6834"
W, H, L, R, T, B = 480, 262, 52, 14, 28, 40
PW, PH = W - L - R, H - T - B


def X(years):
    return L + years * PW / 12


def Y(v):
    return T + (1 - v) * PH


def chart():
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="ct cd" xmlns="http://www.w3.org/2000/svg">',
         '<title id="ct">Share of the end-of-service award paid on resignation, by years of service</title>',
         '<desc id="cd">Pays nothing under 2 years, one third from 2 to 5 years inclusive, two thirds above 5 and under '
         '10 years, and all of it from 10 years (assumed). Version 1.0 paid two thirds at exactly 5 years.</desc>']
    # horizontal grid and labels
    for v, lab in ((0, "0"), (1 / 3, "⅓"), (2 / 3, "⅔"), (1, "all")):
        s.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{W - R}" y2="{Y(v):.1f}" stroke="{RULE}" stroke-width="1"/>')
        s.append(f'<text x="{L - 9}" y="{Y(v) + 3.6:.1f}" text-anchor="end" font-size="11" fill="{INK2}">{lab}</text>')
    # vertical guides at the three edges
    for yr in (2, 5, 10):
        s.append(f'<line x1="{X(yr):.1f}" y1="{T - 6}" x2="{X(yr):.1f}" y2="{Y(0):.1f}" stroke="#bdbcb5" '
                 f'stroke-width="1" stroke-dasharray="2 3"/>')
    # x tick labels
    for yr, lab, bold in ((0, "0", False), (2, "2", True), (5, "5", True), (10, "10", True), (12, "12", False)):
        s.append(f'<text x="{X(yr):.1f}" y="{Y(0) + 17:.1f}" text-anchor="middle" font-size="{12 if bold else 11}" '
                 f'font-weight="{700 if bold else 400}" fill="{INK if bold else INK2}">{lab}</text>')
    s.append(f'<text x="{L + PW / 2:.1f}" y="{H - 5}" text-anchor="middle" font-size="11" fill="{INK2}">'
             f'Years of service</text>')
    # the staircase
    for a, b, v, _ia, _ib in TIERS:
        dash = ' stroke-dasharray="6 4"' if a == 10 else ""
        s.append(f'<line x1="{X(a):.1f}" y1="{Y(v):.1f}" x2="{X(b):.1f}" y2="{Y(v):.1f}" stroke="{BLUE}" '
                 f'stroke-width="2.8" stroke-linecap="round"{dash}/>')
    # closed dots: that day belongs to this tier. Open dots: it belongs to the other side.
    for a, b, v, ia, ib in TIERS:
        for yr, inc in ((a, ia), (b, ib)):
            if yr in (0, 12):
                continue
            fill = BLUE if inc else "#ffffff"
            s.append(f'<circle cx="{X(yr):.1f}" cy="{Y(v):.1f}" r="4.6" fill="{fill}" stroke="{BLUE}" stroke-width="2"/>')
    # tier labels
    for x, y, anchor, t in ((X(1), Y(0) - 9, "middle", "pays nothing"), (X(3.5), Y(1 / 3) - 9, "middle", "pays ⅓"),
                            (X(7.5), Y(2 / 3) - 9, "middle", "pays ⅔"), (X(12), Y(1) - 9, "end", "pays all (assumed)")):
        s.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="11" fill="{INK2}">{t}</text>')
    # the bug: what v1.0 paid at exactly 5 years sits on the two-thirds line, on the wrong side of the edge
    bx, by = X(5), Y(2 / 3)
    s.append(f'<path d="M{bx + 6:.1f},{by - 6:.1f} L{bx + 30:.1f},{by - 36:.1f} L{bx + 40:.1f},{by - 36:.1f}" '
             f'fill="none" stroke="{INK}" stroke-width="1"/>')
    s.append(f'<path d="M{bx:.1f},{by - 8:.1f} L{bx + 8:.1f},{by:.1f} L{bx:.1f},{by + 8:.1f} L{bx - 8:.1f},{by:.1f} Z" '
             f'fill="{ORANGE}" stroke="{INK}" stroke-width="1.3"/>')
    s.append(f'<text x="{bx + 46:.1f}" y="{by - 40:.1f}" font-size="11" font-weight="700" fill="{INK}">'
             f'v1.0 paid {sar(old_5y)} SAR here,</text>')
    s.append(f'<text x="{bx + 46:.1f}" y="{by - 26:.1f}" font-size="11" fill="{INK}">at exactly 5 years of service.</text>')
    # the right answer
    cx, cy = X(5), Y(1 / 3)
    s.append(f'<text x="{cx + 14:.1f}" y="{cy + 4:.1f}" font-size="11" font-weight="700" fill="{INK}">'
             f'Correct: ⅓ = {sar(new_5y)} SAR</text>')
    s.append(f'<text x="{cx + 14:.1f}" y="{cy + 18:.1f}" font-size="11" fill="{INK2}">(monthly wage {WAGE:,} SAR)</text>')
    s.append("</svg>")
    return "".join(s)


qr = segno.make(REPO_URL, error="m").svg_inline(scale=4, dark=INK, light="#ffffff", border=1)

# ----------------------------------------------------------------------------- the page
CSS = f"""
:root {{ --ink:{INK}; --ink2:{INK2}; --muted:{MUTED}; --rule:{RULE}; --blue:{BLUE}; --orange:{ORANGE}; --card:#f6f6f3; }}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; background: #fff; }}
body {{ font-family: "Segoe UI", system-ui, -apple-system, Arial, sans-serif; color: var(--ink); font-size: 9pt; line-height: 1.38;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.page {{ width: 210mm; height: 297mm; padding: 13mm 14mm 10mm; position: relative; overflow: hidden; }}
.eyebrow {{ font-size: 7.5pt; font-weight: 700; letter-spacing: 1.3pt; text-transform: uppercase; color: var(--blue);
           border-bottom: 1.5pt solid var(--ink); padding-bottom: 2.6mm; }}
h1 {{ font-size: 26pt; line-height: 1.07; margin: 5mm 0 2.6mm; font-weight: 800; letter-spacing: -.4pt; max-width: 170mm; }}
h1 em {{ font-style: normal; color: var(--blue); }}
.lead {{ font-size: 10.6pt; line-height: 1.46; color: var(--ink2); margin: 0 0 5mm; max-width: 168mm; }}
.lead b {{ color: var(--ink); }}
h2 {{ font-size: 8.6pt; margin: 0 0 2mm; font-weight: 800; text-transform: uppercase; letter-spacing: .9pt; }}
.hero {{ display: grid; grid-template-columns: 119mm 1fr; gap: 6mm; align-items: start; }}
.chartbox h3 {{ font-size: 9.2pt; margin: 0 0 .5mm; }}
.chartbox .cap {{ font-size: 7.6pt; color: var(--muted); margin: 0 0 1mm; }}
.chartbox svg {{ width: 100%; height: auto; display: block; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 1mm 4.2mm; font-size: 7.4pt; color: var(--ink2); margin-top: 1.2mm; }}
.legend span {{ display: inline-flex; align-items: center; gap: 1.5mm; }}
.legend i {{ display: inline-block; flex: none; }}
.lg-full {{ width: 9px; height: 9px; border-radius: 50%; background: var(--blue); border: 2px solid var(--blue); }}
.lg-open {{ width: 9px; height: 9px; border-radius: 50%; background: #fff; border: 2px solid var(--blue); }}
.lg-dia {{ width: 8px; height: 8px; background: var(--orange); border: 1.2px solid var(--ink); transform: rotate(45deg); margin: 0 1px; }}
.lg-dash {{ width: 16px; border-top: 2.4px dashed var(--blue); }}
.tiles h2 {{ margin-bottom: 2.4mm; }}
.tile {{ border-left: 1.4mm solid var(--blue); background: var(--card); border-radius: 0 2mm 2mm 0; padding: 2.4mm 3mm 2.6mm; margin-bottom: 2.6mm; }}
.tile .k {{ font-size: 7.2pt; font-weight: 700; letter-spacing: .6pt; text-transform: uppercase; color: var(--muted); }}
.tile .sw {{ font-size: 13.5pt; font-weight: 800; line-height: 1.15; margin: .4mm 0 1mm; letter-spacing: -.2pt; }}
.tile .sw span {{ color: var(--blue); }}
.tile p {{ margin: 0; font-size: 7.9pt; color: var(--ink2); line-height: 1.36; }}
.tile p b {{ color: var(--ink); }}
.tile .bug {{ display: inline-block; font-size: 6.8pt; font-weight: 800; letter-spacing: .4pt; color: var(--ink);
             border: .7pt solid var(--ink); border-radius: 1mm; padding: 0 1.1mm; margin-right: 1mm; vertical-align: 1px; }}
.sec {{ margin-top: 4.4mm; }}
table {{ width: 100%; border-collapse: collapse; font-size: 8.2pt; }}
th {{ text-align: left; font-size: 7pt; text-transform: uppercase; letter-spacing: .7pt; color: var(--muted); padding: 0 3mm 1.3mm 0; font-weight: 700; }}
td {{ vertical-align: top; padding: 1.25mm 3mm 1.25mm 0; border-top: .5pt solid var(--rule); color: var(--ink2); }}
td:first-child {{ width: 33mm; font-weight: 700; color: var(--ink); }}
td:nth-child(2) {{ width: 76mm; }}
td .bug {{ font-size: 6.8pt; font-weight: 800; letter-spacing: .3pt; color: var(--ink); white-space: nowrap; }}
.foot {{ position: absolute; left: 14mm; right: 14mm; bottom: 9mm; display: grid; grid-template-columns: 1fr 66mm; gap: 6mm;
        align-items: center; border-top: 1.5pt solid var(--ink); padding-top: 3mm; }}
.foot .small {{ font-size: 7pt; color: var(--ink2); line-height: 1.42; }}
.foot .small b {{ color: var(--ink); }}
.qrbox {{ display: flex; gap: 2.6mm; align-items: center; }}
.qrbox svg {{ width: 19mm; height: 19mm; display: block; flex: none; }}
.qrbox .u {{ font-size: 7pt; color: var(--ink2); line-height: 1.38; overflow-wrap: anywhere; }}
.qrbox .u b {{ color: var(--ink); display: block; font-size: 7.6pt; }}
"""

ROWS = [
    ("Full-award resignations", "Force majeure. A woman leaving within 6 months of marriage or 3 months of childbirth.",
     'The option did not exist <span class="bug">BUG-003</span>'),
    ("Leave requests", "Overlapping dates, zero working days, far above the balance, approving your own request.",
     'All four were accepted <span class="bug">BUG-005 to 008</span>'),
    ("Saudi ID and Iqama",
     'Exactly 10 digits, starting 1 (citizen) or 2 (resident). No duplicates. Iqama expiry for non-Saudis. '
     'Arabic-Indic digits <span dir="rtl" lang="ar">١٢٣</span>.',
     'None of it was checked <span class="bug">BUG-011 to 013, 016</span>'),
    ("Money fields", "A negative salary. The text <b>nan</b>. The text <b>inf</b>.",
     'nan crashed the server; a negative salary was saved <span class="bug">BUG-014, 018</span>'),
    ("Arabic", 'Search for <span dir="rtl" lang="ar">أحمد</span> and <span dir="rtl" lang="ar">احمد</span> '
              '(same name). Right-to-left display.',
     'The variant found nobody; names ran left to right <span class="bug">BUG-017, 026</span>'),
    ("Login and cross-site", "15 wrong passwords in a row. A form posted from another website.",
     'No limit; the request was accepted <span class="bug">BUG-022, 023</span>'),
    ("Unclear rules", "Is leave counted in calendar or working days? What does a resignation after 10 years pay?",
     'Raised as open questions, not guessed <span class="bug">Q1 to Q5</span>'),
]
rows_html = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in ROWS)

HTML = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Where Saudi HR software breaks</title><style>{CSS}</style></head><body>
<div class="page">
  <div class="eyebrow">Field note &nbsp;·&nbsp; Saudi HR software &nbsp;·&nbsp; Test map</div>
  <h1>Where Saudi HR software breaks:<br><em>the fifth anniversary</em></h1>
  <p class="lead">On an employee's fifth anniversary, <b>three payroll rules change on the same day</b>. A system that is one day
  off, or one leap day off, pays the wrong amount. Below is the map of those edges, and what actually failed when a small HR system was
  tested against them.</p>

  <div class="hero">
    <div class="chartbox">
      <h2>The edge, drawn</h2>
      <h3>How much of the end-of-service award a resignation pays</h3>
      <p class="cap">Share of the full award, by years of service. Drawn from the system's own rules code.</p>
      {chart()}
      <div class="legend">
        <span><i class="lg-full"></i>this day is in the step</span>
        <span><i class="lg-open"></i>it is in the next step</span>
        <span><i class="lg-dia"></i>what v1.0 paid</span>
        <span><i class="lg-dash"></i>assumed</span>
      </div>
    </div>
    <div class="tiles">
      <h2>Three rules, one day</h2>
      <div class="tile"><div class="k">End-of-service rate</div>
        <div class="sw">½ <span>→</span> 1 month</div>
        <p>of wage for each year after year 5. v1.0 counted years as days ÷ 365, so three exact years paid
        <b>{sar(old_3y)}</b> instead of <b>{sar(new_3y)}</b> SAR. <span class="bug">BUG-001</span></p></div>
      <div class="tile"><div class="k">Resignation pays</div>
        <div class="sw">⅓ <span>→</span> ⅔</div>
        <p>of the award. v1.0 paid the higher tier on the fifth anniversary itself: <b>twice</b> the right amount. <span class="bug">BUG-002</span></p></div>
      <div class="tile"><div class="k">Annual leave</div>
        <div class="sw">{leave_before} <span>→</span> {leave_on} days</div>
        <p>v1.0 gave {leave_old} days to everyone, however long they had served. <span class="bug">BUG-004</span></p></div>
    </div>
  </div>

  <div class="sec">
    <h2>Seven more places to look</h2>
    <table>
      <tr><th>Where</th><th>The edge to test</th><th>What happened in v1.0</th></tr>
      {rows_html}
    </table>
  </div>

  <div class="foot">
    <div class="small"><b>How this was made.</b> A small fictional HR system, SimpleHR KSA, was tested with {CHECKS} automated
    checks. {N_DEFECTS} defects were found, fixed and retested. Rules come from the official HRSD pages on end-of-service, annual leave and working hours
    (hrsd.gov.sa, knowledge-centre articles 317, 321, 312). This is a QA reading, not legal advice.
    <b>Assumed:</b> the full award on resignation after 10 years. The HRSD page does not say. The demo and its tests were built with AI-assisted tools (Claude Code).</div>
    <div class="qrbox">{qr}<div class="u"><b>Run it yourself</b>{REPO_URL.replace('https://', '')}</div></div>
  </div>
</div>
</body></html>"""

(OUT / f"{NAME}.html").write_text(HTML, encoding="utf-8")

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 794, "height": 1123})
    page.goto((OUT / f"{NAME}.html").as_uri())
    page.wait_for_timeout(300)
    page.pdf(path=str(OUT / f"{NAME}.pdf"), format="A4", print_background=True,
             margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
    page.screenshot(path=str(OUT / f"{NAME}.png"), full_page=False)
    overflow = page.evaluate("""() => {
        const pg = document.querySelector('.page'), foot = document.querySelector('.foot'), sec = document.querySelector('.sec');
        return { footTop: foot.getBoundingClientRect().top, secBottom: sec.getBoundingClientRect().bottom,
                 pageH: pg.getBoundingClientRect().height, scrollH: pg.scrollHeight };
    }""")
    browser.close()
gap = overflow["footTop"] - overflow["secBottom"]
print("pdf + png written to", OUT)
print(f"gap between table and footer: {gap:.0f}px (must be > 0); page content fits: {overflow['scrollH'] <= overflow['pageH'] + 1}")
