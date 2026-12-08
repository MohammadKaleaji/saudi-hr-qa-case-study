"""Build the one-page field note "Where Saudi HR software breaks" in English and Arabic (A4 PDF + PNG each).

Everything on the page is measured, not typed:
  * the staircase chart is drawn from the real `app/rules.py` (the fixed build), and the drawing is
    asserted against that code before it is written;
  * the "v1.0 paid" figures come from running the code at git tag `v1.0-baseline`;
  * the headline numbers come from results/metrics.json and docs/defects.json.
Both languages share the same measured numbers; only the words differ.

Run from the project folder:  python tools/build_field_note.py
Needs: pip install segno playwright   (Microsoft Edge is used for printing)
Output: docs/field-note/where-saudi-hr-software-breaks.{html,pdf,png}      (English, print version)
        docs/field-note/where-saudi-hr-software-breaks-ar.{html,pdf,png}   (Arabic, right-to-left)
        docs/index.html and docs/ar.html                                   (web versions for GitHub Pages)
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


# ----------------------------------------------------------------------------- the words
def words(lang):
    """All text on the page. Numbers come from the measurements above, never typed."""
    if lang == "en":
        return dict(
            lang="en", dir="ltr", title="Where Saudi HR software breaks",
            eyebrow="Field note &nbsp;·&nbsp; Saudi HR software &nbsp;·&nbsp; Test map",
            h1="Where Saudi HR software breaks:<br><em>the fifth anniversary</em>",
            lead="On an employee's fifth anniversary, <b>three payroll rules change on the same day</b>. A system that is one day "
                 "off, or one leap day off, pays the wrong amount. Below is the map of those edges, and what actually failed when a "
                 "small HR system was tested against them.",
            h_edge="The edge, drawn",
            chart_h="How much of the end-of-service award a resignation pays",
            chart_cap="Share of the full award, by years of service. Drawn from the system's own rules code.",
            chart_title="Share of the end-of-service award paid on resignation, by years of service",
            chart_desc="Pays nothing under 2 years, one third from 2 to 5 years inclusive, two thirds above 5 and under 10 years, "
                       "and all of it from 10 years (assumed). Version 1.0 paid two thirds at exactly 5 years.",
            y_all="all", x_title="Years of service",
            tier_labels=("pays nothing", "pays ⅓", "pays ⅔", "pays all (assumed)"),
            bug1=f"v1.0 paid {sar(old_5y)} SAR here,", bug2="at exactly 5 years of service.",
            ok1=f"Correct: ⅓ = {sar(new_5y)} SAR", ok2=f"(monthly wage {WAGE:,} SAR)",
            legend=("this day is in the step", "it is in the next step", "what v1.0 paid", "assumed"),
            h_tiles="Three rules, one day",
            tiles=[
                ("End-of-service rate", "½ <span>→</span> 1 month",
                 f"of wage for each year after year 5. v1.0 counted years as days ÷ 365, so three exact years paid "
                 f"<b>{sar(old_3y)}</b> instead of <b>{sar(new_3y)}</b> SAR.", "BUG-001"),
                ("Resignation pays", "⅓ <span>→</span> ⅔",
                 "of the award. v1.0 paid the higher tier on the fifth anniversary itself: <b>twice</b> the right amount.", "BUG-002"),
                ("Annual leave", f"{leave_before} <span>→</span> {leave_on} days",
                 f"v1.0 gave {leave_old} days to everyone, however long they had served.", "BUG-004"),
            ],
            h_table="Seven more places to look",
            th=("Where", "The edge to test", "What happened in v1.0"),
            rows=[
                ("Full-award resignations", "Force majeure. A woman leaving within 6 months of marriage or 3 months of childbirth.",
                 "The option did not exist", "BUG-003"),
                ("Leave requests", "Overlapping dates, zero working days, far above the balance, approving your own request.",
                 "All four were accepted", "BUG-005 to 008"),
                ("Saudi ID and Iqama",
                 'Exactly 10 digits, starting 1 (citizen) or 2 (resident). No duplicates. Iqama expiry for non-Saudis. '
                 'Arabic-Indic digits <span dir="rtl" lang="ar">١٢٣</span>.',
                 "None of it was checked", "BUG-011 to 013, 016"),
                ("Money fields", "A negative salary. The text <b>nan</b>. The text <b>inf</b>.",
                 "nan crashed the server; a negative salary was saved", "BUG-014, 018"),
                ("Arabic", 'Search for <span dir="rtl" lang="ar">أحمد</span> and <span dir="rtl" lang="ar">احمد</span> '
                           '(same name). Right-to-left display.',
                 "The variant found nobody; names ran left to right", "BUG-017, 026"),
                ("Login and cross-site", "15 wrong passwords in a row. A form posted from another website.",
                 "No limit; the request was accepted", "BUG-022, 023"),
                ("Unclear rules", "Is leave counted in calendar or working days? What does a resignation after 10 years pay?",
                 "Raised as open questions, not guessed", "Q1 to Q5"),
            ],
            foot=f"<b>How this was made.</b> A small fictional HR system, SimpleHR KSA, was tested with {CHECKS} automated "
                 f"checks. {N_DEFECTS} defects were found, fixed and retested. Rules come from the official HRSD pages on "
                 "end-of-service, annual leave and working hours (hrsd.gov.sa, knowledge-centre articles 317, 321, 312). "
                 "This is a QA reading, not legal advice. <b>Assumed:</b> the full award on resignation after 10 years. The HRSD "
                 "page does not say. The demo and its tests were built with AI-assisted tools (Claude Code).",
            qr_title="Run it yourself",
        )
    return dict(
        lang="ar", dir="rtl", title="أين تخطئ أنظمة الموارد البشرية السعودية",
        eyebrow="مذكرة ميدانية &nbsp;·&nbsp; برمجيات الموارد البشرية السعودية &nbsp;·&nbsp; خريطة الاختبار",
        h1="أين تخطئ أنظمة الموارد البشرية السعودية:<br><em>عند الذكرى السنوية الخامسة</em>",
        lead="في الذكرى السنوية الخامسة لأي موظف، <b>تتغير ثلاث قواعد للرواتب والاستحقاقات في اليوم نفسه</b>. والنظام الذي "
             "يخطئ بيومٍ واحد، أو بيوم كبيسة واحد، يصرف مبلغًا خاطئًا. هذه خريطة تلك الحدود، وما فشل فعلًا عند اختبار "
             "نظام موارد بشرية صغير عليها.",
        h_edge="الحدّ الفاصل بالرسم",
        chart_h="كم تصرف مكافأة نهاية الخدمة عند الاستقالة",
        chart_cap="النسبة من المكافأة الكاملة بحسب سنوات الخدمة. مرسومة من شيفرة قواعد النظام نفسه.",
        chart_title="نسبة مكافأة نهاية الخدمة المصروفة عند الاستقالة بحسب سنوات الخدمة",
        chart_desc="لا شيء قبل سنتين، والثلث من سنتين إلى 5 سنوات شاملة، والثلثان بعد 5 سنوات وقبل 10، والكامل من 10 سنوات "
                   "(افتراض). صرف الإصدار 1.0 الثلثين عند 5 سنوات بالضبط.",
        y_all="الكل", x_title="سنوات الخدمة",
        tier_labels=("لا شيء", "الثلث", "الثلثان", "الكامل (مفترض)"),
        bug1=f"الإصدار 1.0 صرف {sar(old_5y)} ريال هنا،", bug2="عند 5 سنوات خدمة بالضبط.",
        ok1=f"الصحيح: الثلث = {sar(new_5y)} ريال", ok2=f"(الراتب الشهري {WAGE:,} ريال)",
        legend=("هذا اليوم ضمن المرحلة", "هو ضمن المرحلة التالية", "ما صرفه الإصدار 1.0", "مفترض"),
        h_tiles="ثلاث قواعد في يوم واحد",
        tiles=[
            ("معدل مكافأة نهاية الخدمة", "نصف شهر <span>←</span> شهر كامل",
             f"من الأجر عن كل سنة بعد السنة الخامسة. كان الإصدار 1.0 يحسب السنوات بقسمة الأيام على 365، فصرف لثلاث سنوات "
             f"كاملة <b>{sar(old_3y)}</b> بدلًا من <b>{sar(new_3y)}</b> ريال.", "BUG-001"),
            ("الاستقالة تصرف", "الثلث <span>←</span> الثلثان",
             "من المكافأة. صرف الإصدار 1.0 الشريحة الأعلى في الذكرى الخامسة نفسها: أي <b>ضعف</b> المبلغ الصحيح.", "BUG-002"),
            ("الإجازة السنوية", f"{leave_before} <span>←</span> {leave_on} يومًا",
             f"منح الإصدار 1.0 الجميع {leave_old} يومًا، مهما طالت مدة خدمتهم.", "BUG-004"),
        ],
        h_table="سبعة مواضع أخرى للفحص",
        th=("الموضع", "الحالة الحدّية المطلوب اختبارها", "ما حدث في الإصدار 1.0"),
        rows=[
            ("الاستقالة بكامل المكافأة", "القوة القاهرة. امرأة تترك العمل خلال 6 أشهر من الزواج أو 3 أشهر من الولادة.",
             "الخيار لم يكن موجودًا", "BUG-003"),
            ("طلبات الإجازة", "تواريخ متداخلة، صفر أيام عمل، تجاوز كبير للرصيد، واعتماد الموظف لطلبه بنفسه.",
             "قُبلت الحالات الأربع", "BUG-005 – 008"),
            ("الهوية والإقامة",
             'عشرة أرقام بالضبط، تبدأ بـ 1 (مواطن) أو 2 (مقيم). عدم تكرار الرقم. تاريخ انتهاء الإقامة لغير السعوديين. '
             'الأرقام الهندية <span dir="rtl" lang="ar">١٢٣</span>.',
             "لم يُتحقق من أي منها", "BUG-011 – 013, 016"),
            ("الحقول المالية", "راتب سالب. النص <b>nan</b>. النص <b>inf</b>.",
             "تسبّب nan في تعطّل الخادم، وحُفظ الراتب السالب", "BUG-014, 018"),
            ("اللغة العربية", 'البحث عن «<span dir="rtl" lang="ar">أحمد</span>» و«<span dir="rtl" lang="ar">احمد</span>» '
                              '(الاسم نفسه). العرض من اليمين إلى اليسار.',
             "الكتابة الأخرى لم تُظهر أي نتيجة، وظهرت الأسماء من اليسار إلى اليمين", "BUG-017, 026"),
            ("الدخول والطلبات الخارجية", "15 كلمة مرور خاطئة متتالية. نموذج مُرسل من موقع آخر.",
             "لا حدّ للمحاولات، وقُبل الطلب", "BUG-022, 023"),
            ("قواعد غير واضحة", "هل تُحسب الإجازة بالأيام التقويمية أم بأيام العمل؟ وماذا تصرف الاستقالة بعد 10 سنوات؟",
             "رُفعت أسئلة مفتوحة ولم تُخمَّن الإجابة", "Q1 – Q5"),
        ],
        foot=f"<b>كيف أُعدّت هذه الصفحة.</b> اختُبر نظام موارد بشرية وهمي صغير، <bdi>SimpleHR KSA</bdi>، بـ {CHECKS} فحصًا آليًا؛ "
             f"وُجد {N_DEFECTS} عيبًا وأُصلحت جميعها وأُعيد اختبارها. القواعد من صفحات وزارة الموارد البشرية والتنمية الاجتماعية "
             "الرسمية عن مكافأة نهاية الخدمة والإجازة السنوية وساعات العمل (<bdi>hrsd.gov.sa</bdi>، المقالات 317 و321 و312). "
             "هذه قراءة من منظور اختبار الجودة وليست استشارة قانونية. <b>افتراض:</b> صرف كامل المكافأة عند الاستقالة بعد "
             "10 سنوات، فصفحة الوزارة لا تنص على ذلك. بُني النظام التجريبي واختباراته بأدوات مدعومة بالذكاء الاصطناعي "
             "(<bdi>Claude Code</bdi>).",
        qr_title="جرّبه بنفسك",
    )


# ----------------------------------------------------------------------------- the chart (inline SVG)
INK, INK2, MUTED, RULE, BLUE, ORANGE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#1c5cab", "#eb6834"
W, H, L, R, T, B = 480, 262, 52, 14, 28, 40
PW, PH = W - L - R, H - T - B


def X(years):
    return L + years * PW / 12


def Y(v):
    return T + (1 - v) * PH


def chart(w):
    ar = w["lang"] == "ar"
    d = ' direction="rtl"' if ar else ""
    # The drawing keeps a left-to-right number line in both languages; only the labels change.
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="ct cd" xmlns="http://www.w3.org/2000/svg" '
         f'style="direction:ltr">',
         f'<title id="ct">{w["chart_title"]}</title><desc id="cd">{w["chart_desc"]}</desc>']
    for v, lab in ((0, "0"), (1 / 3, "⅓"), (2 / 3, "⅔"), (1, w["y_all"])):
        s.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{W - R}" y2="{Y(v):.1f}" stroke="{RULE}" stroke-width="1"/>')
        s.append(f'<text x="{L - 9}" y="{Y(v) + 3.6:.1f}" text-anchor="end" font-size="11" fill="{INK2}">{lab}</text>')
    for yr in (2, 5, 10):
        s.append(f'<line x1="{X(yr):.1f}" y1="{T - 6}" x2="{X(yr):.1f}" y2="{Y(0):.1f}" stroke="#bdbcb5" '
                 f'stroke-width="1" stroke-dasharray="2 3"/>')
    for yr, lab, bold in ((0, "0", False), (2, "2", True), (5, "5", True), (10, "10", True), (12, "12", False)):
        s.append(f'<text x="{X(yr):.1f}" y="{Y(0) + 17:.1f}" text-anchor="middle" font-size="{12 if bold else 11}" '
                 f'font-weight="{700 if bold else 400}" fill="{INK if bold else INK2}">{lab}</text>')
    s.append(f'<text x="{L + PW / 2:.1f}" y="{H - 5}" text-anchor="middle" font-size="11" fill="{INK2}"{d}>{w["x_title"]}</text>')
    for a, b, v, _ia, _ib in TIERS:
        dash = ' stroke-dasharray="6 4"' if a == 10 else ""
        s.append(f'<line x1="{X(a):.1f}" y1="{Y(v):.1f}" x2="{X(b):.1f}" y2="{Y(v):.1f}" stroke="{BLUE}" '
                 f'stroke-width="2.8" stroke-linecap="round"{dash}/>')
    # closed dot: that day belongs to this step. Open dot: it belongs to the other side.
    for a, b, v, ia, ib in TIERS:
        for yr, inc in ((a, ia), (b, ib)):
            if yr in (0, 12):
                continue
            fill = BLUE if inc else "#ffffff"
            s.append(f'<circle cx="{X(yr):.1f}" cy="{Y(v):.1f}" r="4.6" fill="{fill}" stroke="{BLUE}" stroke-width="2"/>')
    t0, t1, t2, t3 = w["tier_labels"]
    right = X(12) if not ar else X(11)
    for x, y, anchor, t in ((X(1), Y(0) - 9, "middle", t0), (X(3.5), Y(1 / 3) - 9, "middle", t1),
                            (X(7.5), Y(2 / 3) - 9, "middle", t2),
                            (right, Y(1) - 9, "end" if not ar else "middle", t3)):
        s.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="11" fill="{INK2}"{d}>{t}</text>')
    # the bug: what v1.0 paid at exactly 5 years sits on the two-thirds line, on the wrong side of the edge
    bx, by = X(5), Y(2 / 3)
    s.append(f'<path d="M{bx + 6:.1f},{by - 6:.1f} L{bx + 30:.1f},{by - 36:.1f} L{bx + 40:.1f},{by - 36:.1f}" '
             f'fill="none" stroke="{INK}" stroke-width="1"/>')
    s.append(f'<path d="M{bx:.1f},{by - 8:.1f} L{bx + 8:.1f},{by:.1f} L{bx:.1f},{by + 8:.1f} L{bx - 8:.1f},{by:.1f} Z" '
             f'fill="{ORANGE}" stroke="{INK}" stroke-width="1.3"/>')
    cx, cy = X(5), Y(1 / 3)
    if not ar:
        s.append(f'<text x="{bx + 46:.1f}" y="{by - 40:.1f}" font-size="11" font-weight="700" fill="{INK}">{w["bug1"]}</text>')
        s.append(f'<text x="{bx + 46:.1f}" y="{by - 26:.1f}" font-size="11" fill="{INK}">{w["bug2"]}</text>')
        s.append(f'<text x="{cx + 14:.1f}" y="{cy + 4:.1f}" font-size="11" font-weight="700" fill="{INK}">{w["ok1"]}</text>')
        s.append(f'<text x="{cx + 14:.1f}" y="{cy + 18:.1f}" font-size="11" fill="{INK2}">{w["ok2"]}</text>')
    else:  # centred, right-to-left text blocks so the mixed Arabic and numbers keep their reading order
        mx = bx + 46 + 82
        s.append(f'<text x="{mx:.1f}" y="{by - 40:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{INK}"{d}>{w["bug1"]}</text>')
        s.append(f'<text x="{mx:.1f}" y="{by - 26:.1f}" text-anchor="middle" font-size="11.5" fill="{INK}"{d}>{w["bug2"]}</text>')
        ox = cx + 14 + 82
        s.append(f'<text x="{ox:.1f}" y="{cy + 4:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{INK}"{d}>{w["ok1"]}</text>')
        s.append(f'<text x="{ox:.1f}" y="{cy + 18:.1f}" text-anchor="middle" font-size="11.5" fill="{INK2}"{d}>{w["ok2"]}</text>')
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
.tile {{ border-inline-start: 1.4mm solid var(--blue); background: var(--card); border-start-end-radius: 2mm; border-end-end-radius: 2mm;
        padding: 2.4mm 3mm 2.6mm; margin-bottom: 2.6mm; }}
.tile .k {{ font-size: 7.2pt; font-weight: 700; letter-spacing: .6pt; text-transform: uppercase; color: var(--muted); }}
.tile .sw {{ font-size: 13.5pt; font-weight: 800; line-height: 1.15; margin: .4mm 0 1mm; letter-spacing: -.2pt; }}
.tile .sw span {{ color: var(--blue); }}
.tile p {{ margin: 0; font-size: 7.9pt; color: var(--ink2); line-height: 1.36; }}
.tile p b {{ color: var(--ink); }}
.bug {{ display: inline-block; direction: ltr; unicode-bidi: isolate; white-space: nowrap; font-size: 6.8pt; font-weight: 800;
       letter-spacing: .3pt; color: var(--ink); }}
.tile .bug {{ border: .7pt solid var(--ink); border-radius: 1mm; padding: 0 1.1mm; margin-inline-end: 1mm; vertical-align: 1px; }}
.sec {{ margin-top: 4.4mm; }}
table {{ width: 100%; border-collapse: collapse; font-size: 8.2pt; }}
th {{ text-align: start; font-size: 7pt; text-transform: uppercase; letter-spacing: .7pt; color: var(--muted); padding: 0 0 1.3mm; padding-inline-end: 3mm; font-weight: 700; }}
td {{ vertical-align: top; text-align: start; padding: 1.25mm 0; padding-inline-end: 3mm; border-top: .5pt solid var(--rule); color: var(--ink2); }}
td:first-child {{ width: 33mm; font-weight: 700; color: var(--ink); }}
td:nth-child(2) {{ width: 76mm; }}
.foot {{ position: absolute; left: 14mm; right: 14mm; bottom: 9mm; display: grid; grid-template-columns: 1fr 66mm; gap: 6mm;
        align-items: center; border-top: 1.5pt solid var(--ink); padding-top: 3mm; }}
.foot .small {{ font-size: 7pt; color: var(--ink2); line-height: 1.42; }}
.foot .small b {{ color: var(--ink); }}
.qrbox {{ display: flex; gap: 2.6mm; align-items: center; }}
.qrbox svg {{ width: 19mm; height: 19mm; display: block; flex: none; }}
.qrbox .u {{ font-size: 7pt; color: var(--ink2); line-height: 1.38; overflow-wrap: anywhere; }}
.qrbox .u b {{ color: var(--ink); display: block; font-size: 7.6pt; }}
.qrbox .u bdi {{ display: block; direction: ltr; text-align: start; }}
/* Arabic: no letter-spacing or capitals (they break joined letters), a little more size and air */
[lang=ar] * {{ letter-spacing: 0 !important; text-transform: none !important; }}
[lang=ar] body {{ font-size: 9.4pt; line-height: 1.45; }}
[lang=ar] h1 {{ font-size: 22pt; line-height: 1.2; margin: 4mm 0 2mm; }}
[lang=ar] .lead {{ font-size: 10.2pt; line-height: 1.55; margin-bottom: 4mm; }}
[lang=ar] .eyebrow {{ font-size: 8.2pt; padding-bottom: 2.2mm; }}
[lang=ar] h2 {{ font-size: 9.6pt; }}
[lang=ar] .hero {{ grid-template-columns: 108mm 1fr; gap: 5mm; }}
[lang=ar] .chartbox h3 {{ font-size: 9.8pt; }}
[lang=ar] .chartbox .cap {{ font-size: 8pt; }}
[lang=ar] .legend {{ font-size: 7.8pt; }}
[lang=ar] .tile {{ padding: 2mm 2.6mm 2.2mm; margin-bottom: 2.2mm; }}
[lang=ar] .tile .k {{ font-size: 7.8pt; }}
[lang=ar] .tile .sw {{ font-size: 12.5pt; }}
[lang=ar] .tile p {{ font-size: 8.1pt; line-height: 1.42; }}
[lang=ar] .sec {{ margin-top: 3.4mm; }}
[lang=ar] table {{ font-size: 8.3pt; }}
[lang=ar] th {{ font-size: 7.8pt; }}
[lang=ar] td {{ line-height: 1.38; padding-top: 1mm; padding-bottom: 1mm; }}
[lang=ar] td:first-child {{ width: 31mm; }}
[lang=ar] td:nth-child(2) {{ width: 78mm; }}
[lang=ar] .foot .small {{ font-size: 7.3pt; line-height: 1.5; }}
[lang=ar] .qrbox .u {{ font-size: 7.2pt; }}
[lang=ar] .qrbox .u b {{ font-size: 8pt; }}
"""


def page_html(w):
    rows = "".join(
        f'<tr><td>{a}</td><td>{b}</td><td>{c} <span class="bug">{e}</span></td></tr>' for a, b, c, e in w["rows"])
    tiles = "".join(
        f'<div class="tile"><div class="k">{k}</div><div class="sw">{sw}</div><p>{p} <span class="bug">{b}</span></p></div>'
        for k, sw, p, b in w["tiles"])
    th = "".join(f"<th>{t}</th>" for t in w["th"])
    lg = w["legend"]
    return f"""<!doctype html>
<html lang="{w['lang']}" dir="{w['dir']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{w['title']}</title><style>{CSS}</style></head><body>
<div class="page">
  <div class="eyebrow">{w['eyebrow']}</div>
  <h1>{w['h1']}</h1>
  <p class="lead">{w['lead']}</p>

  <div class="hero">
    <div class="chartbox">
      <h2>{w['h_edge']}</h2>
      <h3>{w['chart_h']}</h3>
      <p class="cap">{w['chart_cap']}</p>
      {chart(w)}
      <div class="legend">
        <span><i class="lg-full"></i>{lg[0]}</span>
        <span><i class="lg-open"></i>{lg[1]}</span>
        <span><i class="lg-dia"></i>{lg[2]}</span>
        <span><i class="lg-dash"></i>{lg[3]}</span>
      </div>
    </div>
    <div class="tiles">
      <h2>{w['h_tiles']}</h2>
      {tiles}
    </div>
  </div>

  <div class="sec">
    <h2>{w['h_table']}</h2>
    <table>
      <tr>{th}</tr>
      {rows}
    </table>
  </div>

  <div class="foot">
    <div class="small">{w['foot']}</div>
    <div class="qrbox">{qr}<div class="u"><b>{w['qr_title']}</b><bdi dir="ltr">{REPO_URL.replace('https://', '')}</bdi></div></div>
  </div>
</div>
</body></html>"""



# ----------------------------------------------------------------------------- web versions (GitHub Pages)
_user, _repo = REPO_URL.rstrip("/").split("/")[-2:]
PAGES_BASE = f"https://{_user.lower()}.github.io/{_repo}"
WEB_CSS = """
@media screen { html, body { background: #e9e8e2; } .page { background: #fff; margin: 0 auto 28px; box-shadow: 0 1px 10px rgba(0,0,0,.2); }
  .bar { width: 210mm; margin: 0 auto; padding: 12px 2px; display: flex; justify-content: space-between; align-items: center;
         font-size: 14px; } .bar a { color: #1c5cab; font-weight: 700; text-decoration: none; } .bar a:hover { text-decoration: underline; } }
@media print { .bar { display: none; } }
"""
WEB = {
    "en": dict(file="index.html", pdf="field-note/where-saudi-hr-software-breaks.pdf", png="where-saudi-hr-software-breaks.png",
               other="ar.html", other_label="العربية", pdf_label="Download PDF",
               desc="A one-page test map: three Saudi payroll rules change on an employee's fifth anniversary, and what failed "
                    "when a small HR system was tested against them."),
    "ar": dict(file="ar.html", pdf="field-note/where-saudi-hr-software-breaks-ar.pdf", png="where-saudi-hr-software-breaks-ar.png",
               other="index.html", other_label="English", pdf_label="تنزيل PDF",
               desc="خريطة اختبار من صفحة واحدة: ثلاث قواعد للرواتب تتغير عند الذكرى الخامسة للموظف، وما فشل عند اختبار "
                    "نظام موارد بشرية صغير عليها."),
}


def web_html(lang):
    w, c = words(lang), WEB[lang]
    h = page_html(w)
    # A phone shows the A4 page scaled to fit, instead of a sideways scroll.
    h = h.replace('content="width=device-width, initial-scale=1"', 'content="width=794"')
    og = (f'<meta name="description" content="{c["desc"]}"><meta property="og:type" content="article">'
          f'<meta property="og:title" content="{w["title"]}"><meta property="og:description" content="{c["desc"]}">'
          f'<meta property="og:image" content="{PAGES_BASE}/field-note/{c["png"]}"><meta name="twitter:card" content="summary_large_image">')
    bar = (f'<div class="bar"><a href="{c["pdf"]}">{c["pdf_label"]}</a><a href="{c["other"]}" lang="{"en" if lang == "ar" else "ar"}">'
           f'{c["other_label"]}</a></div>')
    h = h.replace("</style></head><body>", WEB_CSS + "</style>" + og + "</head><body>" + bar)
    (ROOT / "docs" / c["file"]).write_text(h, encoding="utf-8")


# ----------------------------------------------------------------------------- print both
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge", headless=True)
    for lang, stem in (("en", NAME), ("ar", NAME + "-ar")):
        (OUT / f"{stem}.html").write_text(page_html(words(lang)), encoding="utf-8")
        web_html(lang)
        page = browser.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=2)
        page.goto((OUT / f"{stem}.html").as_uri())
        page.wait_for_timeout(300)
        page.pdf(path=str(OUT / f"{stem}.pdf"), format="A4", print_background=True,
                 margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        page.screenshot(path=str(OUT / f"{stem}.png"), full_page=False)
        m = page.evaluate("""() => {
            const pg = document.querySelector('.page'), foot = document.querySelector('.foot'), sec = document.querySelector('.sec');
            return { footTop: foot.getBoundingClientRect().top, secBottom: sec.getBoundingClientRect().bottom,
                     pageH: pg.getBoundingClientRect().height, scrollH: pg.scrollHeight };
        }""")
        page.close()
        gap = m["footTop"] - m["secBottom"]
        print(f"[{lang}] written {stem}.pdf | gap table-to-footer {gap:.0f}px (must be > 0) | fits: {m['scrollH'] <= m['pageH'] + 1}")
        assert gap > 0 and m["scrollH"] <= m["pageH"] + 1, f"{lang} page overflows"
    browser.close()
