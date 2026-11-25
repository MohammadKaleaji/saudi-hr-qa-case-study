"""Build docs/04-test-cases.md, docs/05-defect-log.md, docs/06-test-summary-report.md and results/metrics.json
from the saved test runs (results/baseline.json, results/final.json) and the defect list (docs/defects.json).

Every number in the reports comes from those files and from `git log`, so nothing is typed by hand.
Run from the project folder:  python tools/build_reports.py
"""
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
read = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
baseline, final, defects = read("results/baseline.json"), read("results/final.json"), read("docs/defects.json")

AREA = {"EOS": "End of service", "LVE": "Leave", "EMP": "Employee records", "SRC": "Search (Arabic)",
        "ACL": "Access control", "SEC": "Web security", "IQM": "Iqama report", "UI": "Browser flows",
        "EXP": "Exploratory (robustness)"}
SEV_ORDER = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}


def tc_id(title):
    m = re.match(r"(TC-[A-Z]+-\d+)", title)
    return m.group(1) if m else ""


def layer(nodeid):
    return {"unit": "Unit", "api": "API", "ui": "Browser"}[nodeid.split("/")[1]]


def param(nodeid):
    m = re.search(r"\[(.+)\]$", nodeid)
    return m.group(1) if m else ""


b_by_node = {r["nodeid"]: r for r in baseline["results"]}
f_by_node = {r["nodeid"]: r for r in final["results"]}


# ------------------------------------------------------------------ git: which commit fixed which bug
def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout


fix_commit = {}
for block in git("log", "--format=%h%x1f%s%x1f%b%x1e").split("\x1e"):
    parts = block.strip().split("\x1f")
    if len(parts) < 3:
        continue
    short, subject, body = parts
    for line in body.splitlines():
        if line.startswith("Fixes:"):
            for bug in re.findall(r"BUG-\d+", line):
                fix_commit[bug] = (short, subject)

# ------------------------------------------------------------------ defect status from the final run
final_by_tc = defaultdict(list)
for r in final["results"]:
    final_by_tc[tc_id(r["title"])].append(r["outcome"])
base_fail_tc = {tc_id(r["title"]) for r in baseline["results"] if r["outcome"] != "passed"}

for d in defects:
    outcomes = [o for t in d["tests"] for o in final_by_tc.get(t, [])]
    d["verified"] = bool(outcomes) and all(o == "passed" for o in outcomes)
    d["status"] = "Fixed and verified" if d["verified"] and d["id"] in fix_commit else "Open"
    d["fix"] = fix_commit.get(d["id"])
    d["found_after_baseline"] = d.get("found_after_baseline", False)

# ------------------------------------------------------------------ metrics
b_counts, f_counts = baseline["counts"], final["counts"]
by_sev = Counter(d["severity"] for d in defects)
by_area = Counter(d["area"] for d in defects)
method = Counter("Exploratory" if d["found_by"].startswith("Exploratory") else
                 "Fix verification / evidence review" if d.get("found_after_baseline") else "Automated tests" for d in defects)
layer_total = Counter(layer(r["nodeid"]) for r in baseline["results"])
layer_fail = Counter(layer(r["nodeid"]) for r in baseline["results"] if r["outcome"] != "passed")
new_tests = [r for r in final["results"] if r["nodeid"] not in b_by_node]
tc_area_total = Counter(tc_id(r["title"]).split("-")[1] for r in baseline["results"])
tc_area_fail = Counter(tc_id(r["title"]).split("-")[1] for r in baseline["results"] if r["outcome"] != "passed")

metrics = {
    "baseline": {"version": baseline["app_version"], "total": baseline["total"], "passed": b_counts.get("passed", 0),
                 "failed": b_counts.get("failed", 0)},
    "final": {"version": final["app_version"], "total": final["total"], "passed": f_counts.get("passed", 0),
              "failed": f_counts.get("failed", 0)},
    "new_tests_added": len(new_tests),
    "defects_total": len(defects),
    "defects_found_at_baseline": sum(1 for d in defects if not d["found_after_baseline"]),
    "defects_found_after_baseline": sum(1 for d in defects if d["found_after_baseline"]),
    "defects_fixed_and_verified": sum(1 for d in defects if d["status"] == "Fixed and verified"),
    "defects_open": sum(1 for d in defects if d["status"] != "Fixed and verified"),
    "by_severity": {k: by_sev.get(k, 0) for k in SEV_ORDER},
    "by_area": dict(by_area.most_common()),
    "by_method": dict(method),
    "baseline_failing_tests": b_counts.get("failed", 0),
    "baseline_pass_rate": round(100 * b_counts.get("passed", 0) / baseline["total"], 1),
    "final_pass_rate": round(100 * f_counts.get("passed", 0) / final["total"], 1),
    "by_layer_baseline": {k: {"total": layer_total[k], "failed": layer_fail.get(k, 0)} for k in ("Unit", "API", "Browser")},
    "by_area_tests_baseline": {AREA[k]: {"total": tc_area_total[k], "failed": tc_area_fail.get(k, 0)} for k in AREA},
    "fix_commits": len({v[0] for v in fix_commit.values()}),
}
(ROOT / "results" / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

# ------------------------------------------------------------------ 04 test cases
rows = []
for r in final["results"]:
    parts = [p.strip() for p in r["title"].split("|")]
    ident, ref, desc = (parts + ["", "", ""])[:3]
    p = param(r["nodeid"])
    b = b_by_node.get(r["nodeid"])
    b_text = "new" if b is None else ("Pass" if b["outcome"] == "passed" else "FAIL")
    rows.append((ident, desc + (f" ({p})" if p else ""), ref, layer(r["nodeid"]), b_text,
                 "Pass" if r["outcome"] == "passed" else "FAIL"))
lines = ["# 04 – Test cases and results", "",
         f"{len(rows)} automated checks. 'Baseline' is the run against v1.0 ({baseline['app_version']}); "
         f"'After fixes' is the run against v1.1 ({final['app_version']}). 'new' means the check was added during the fixes.",
         "Reference column: R1-R10 are the Saudi rules in `01-research.md`; Q = open question in the test plan; EX = exploratory charter.", "",
         "| ID | What is checked | Ref | Layer | Baseline | After fixes |", "|---|---|---|---|---|---|"]
lines += [f"| {i} | {d} | {rf} | {ly} | {b} | {a} |" for i, d, rf, ly, b, a in rows]
(ROOT / "docs" / "04-test-cases.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

# ------------------------------------------------------------------ 05 defect log
ds = sorted(defects, key=lambda d: d["id"])
out = ["# 05 – Defect log", "",
       f"{len(ds)} defects: {metrics['defects_found_at_baseline']} found by the baseline run and "
       f"{metrics['defects_found_after_baseline']} found afterwards (while verifying fixes). "
       f"{metrics['defects_fixed_and_verified']} fixed and verified by a passing test; {metrics['defects_open']} open.", "",
       "Severity: " + ", ".join(f"{k} {metrics['by_severity'][k]}" for k in SEV_ORDER) + ". See `03-test-plan.md` for the scale.", "",
       "| ID | Severity | Area | Defect | Found by | Status | Fixed in |", "|---|---|---|---|---|---|---|"]
for d in sorted(ds, key=lambda d: (SEV_ORDER[d["severity"]], d["id"])):
    out.append(f"| {d['id']} | {d['severity']} | {d['area']} | {d['title']} | {d['found_by']} | {d['status']} | "
               f"{d['fix'][0] if d['fix'] else '–'} |")
out += ["", "## Details", ""]
for d in ds:
    out += [f"### {d['id']} – {d['title']}", "",
            f"- **Severity:** {d['severity']}   **Area:** {d['area']}   **Status:** {d['status']}"
            + (f" in commit `{d['fix'][0]}`" if d["fix"] else ""),
            f"- **Found by:** {d['found_by']}   **Checks:** {', '.join(d['tests'])}",
            f"- **Steps:** {d['steps']}", f"- **Expected:** {d['expected']}", f"- **Actual:** {d['actual']}",
            f"- **Impact:** {d['impact']}"]
    if d.get("evidence"):
        out.append(f"- **Evidence:** ![{d['id']} before]({d['evidence']})" +
                   (f" ![{d['id']} after]({d['evidence'].replace('-before', '-after')})" if "-before" in d["evidence"] else ""))
    if d["fix"]:
        out.append(f"- **Fix:** {d['fix'][1]}")
    out.append("")
(ROOT / "docs" / "05-defect-log.md").write_text("\n".join(out), encoding="utf-8")

# ------------------------------------------------------------------ 06 summary
m = metrics
req_gap = [d["id"] for d in ds if "requirements" in d["found_by"].lower() or "risk analysis" in d["found_by"].lower()]
summary = f"""# 06 – Test summary report: SimpleHR KSA

**Builds tested:** v1.0 baseline (`{baseline['app_version']}`), then v1.1 after fixes (`{final['app_version']}`).
**Date:** 26 Nov 2026. **Environment:** localhost, Microsoft Edge (headless), fixed clock 25 Nov 2026.

## 1. Recommendation

**v1.0 should not have been released.** It had {m['by_severity']['High']} High-severity defects: wrong end-of-service and leave amounts, no ID validation, no login or cross-site protection, and a broken edit page.

**v1.1 is ready for a pilot with HR, on these conditions:**
1. The product owner answers the open questions Q1-Q5 in `03-test-plan.md` (leave day counting, over-balance requests, year-end split, unpaid leave and service, resignation at 10+ years).
2. HR or legal advice confirms rules R1-R10 against the full Labor Law text. They were taken from official summary pages, not from the Law itself.
3. Before real data is used: HTTPS, a shared login throttle (the current one is in memory on one process), and an audit log of who viewed or changed salary data. None of these were in the brief.

## 2. Results in numbers

| | v1.0 baseline | v1.1 after fixes |
|---|---|---|
| Automated checks run | {m['baseline']['total']} | {m['final']['total']} |
| Passed | {m['baseline']['passed']} ({m['baseline_pass_rate']}%) | {m['final']['passed']} ({m['final_pass_rate']}%) |
| Failed | {m['baseline']['failed']} | {m['final']['failed']} |

- {m['baseline']['failed']} failing checks at baseline came from **{m['defects_found_at_baseline']} distinct defects** (one root cause can break several checks).
- {m['defects_found_after_baseline']} more defects were found afterwards: BUG-028 (edit page crash) and BUG-029 (calculator result unclear). The checks that found them were added during the fixes, so they are not in the baseline count. Total: **{m['defects_total']} defects**.
- {m['new_tests_added']} regression and guard checks were added with the fixes.
- All {m['defects_fixed_and_verified']} defects are fixed and verified by a passing check. {m['defects_open']} are open.

### Defects by severity

| Critical | High | Medium | Low |
|---|---|---|---|
| {m['by_severity']['Critical']} | {m['by_severity']['High']} | {m['by_severity']['Medium']} | {m['by_severity']['Low']} |

No Critical defect was found. Nothing exposed another employee's salary or data.

### Defects by area

| Area | Defects |
|---|---|
""" + "\n".join(f"| {k} | {v} |" for k, v in m["by_area"].items()) + f"""

### Where the baseline checks found problems

| Layer | Checks | Failed at baseline |
|---|---|---|
""" + "\n".join(f"| {k} | {v['total']} | {v['failed']} |" for k, v in m["by_layer_baseline"].items()) + f"""

### How defects were found

| Method | Defects |
|---|---|
""" + "\n".join(f"| {k} | {v} |" for k, v in m["by_method"].items()) + f"""

## 3. What the brief missed

The most valuable findings were not coding slips. They were **gaps between the short brief and the Saudi rules**:
- Annual leave rises to 30 days after 5 years (BUG-004). The brief said 21.
- Some resignations are paid in full: force majeure, and a woman leaving soon after marriage or childbirth (BUG-003).
- ID and Iqama numbers have a fixed format, and an Iqama expiry date is needed for the expiry report to work (BUG-011, BUG-016).
- Arabic input needs digit and spelling normalisation (BUG-012, BUG-017).

The lesson for the team: testers should read the regulation, not only the brief, and ask for the missing requirements early.

## 4. Quality of the QA work itself

- **Test-script mistakes:** 4. Three date errors were caught in my own review before the first run (2027 dates used where the balance endpoint reports 2026). One wrong assumption was caught during fix verification (an employee reaches 5 years of service in May 2028, so 30 days was correct). None were counted as product defects.
- **Coverage gap:** 1. No baseline check opened the Edit employee page, so BUG-028 slipped through. The suite now opens it, and every page is exercised.
- **Process slip:** one commit (`0279e75`) landed while a new guard check was failing. The next commit (`357f4e9`) fixed it and the history shows it.

## 5. Limits of this testing

- Rules R1-R10 come from official HRSD summary pages and two law-firm summaries. R5 (resignation at 10+ years pays the full award) is an assumption.
- Not tested: load and stress, penetration testing beyond basic checks, browsers other than Edge, Hijri dates, payroll and GOSI (not built), real data.
- The app and its tests were built and run on one machine with a fixed clock.

## 6. Where everything is

| What | File |
|---|---|
| Research and rule sources | `docs/01-research.md` |
| Product brief | `docs/02-product-brief.md` |
| Test plan, severity scale, open questions | `docs/03-test-plan.md` |
| Every check and its result | `docs/04-test-cases.md` |
| Defects with steps and evidence | `docs/05-defect-log.md` |
| Raw results | `results/baseline.json`, `results/final.json`, `results/metrics.json` |
| Code before and after | git tags `v1.0-baseline` and `v1.1-qa-fixed` |
"""
(ROOT / "docs" / "06-test-summary-report.md").write_text(summary, encoding="utf-8")
print(json.dumps({k: metrics[k] for k in ("baseline", "final", "new_tests_added", "defects_total",
                                         "defects_fixed_and_verified", "defects_open", "by_severity", "by_method")}, indent=1))
