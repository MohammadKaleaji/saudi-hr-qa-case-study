# SimpleHR KSA: a QA case study

A small HR system for a Saudi company, tested like a QA engineer would test it on the job. The project covers research on where Saudi HR software tends to break, a test plan, 142 automated checks, 29 defects found, and every fix retested.

> **Read this first.** The demo system and its tests were built with AI-assisted tools (Claude Code). All data is fictional. The findings come from real test runs, but they say nothing about any real company's product. The Saudi rules were taken from official ministry summary pages and law-firm summaries. This is not legal advice (see `docs/01-research.md` for sources and what was left out).

**One-page summary:** [open the page](https://mohammadkaleaji.github.io/saudi-hr-qa-case-study/) · [PDF](https://mohammadkaleaji.github.io/saudi-hr-qa-case-study/field-note/where-saudi-hr-software-breaks.pdf) · [النسخة العربية](https://mohammadkaleaji.github.io/saudi-hr-qa-case-study/ar.html)

<a href="https://mohammadkaleaji.github.io/saudi-hr-qa-case-study/"><img src="docs/field-note/where-saudi-hr-software-breaks.png" alt="One-page summary: where Saudi HR software breaks, the fifth anniversary" width="430"></a>

## Results at a glance

| | Original build (v1.0) | Fixed build (v1.1) |
|---|---|---|
| Automated checks | 129 | 142 |
| Passed | 88 | 142 |
| Failed | 41 | 0 |

- **29 defects** found: 7 High, 11 Medium, 11 Low, none Critical. All fixed and verified.
- 27 defects came from the first run (41 failing checks share 27 root causes). Two more were found later: one crashed edit page that the first suite did not cover, and one unclear calculator result.
- Most valuable findings: gaps between a short brief and the Saudi rules, for example **30 days of annual leave after 5 years** and **full end-of-service pay for force majeure resignations**.

## What is in here

| Folder or file | What it holds |
|---|---|
| `docs/01-research.md` | Seven risk areas in Saudi HR software, the rules used as the test oracle, and the rules deliberately left out |
| `docs/02-product-brief.md` | The short brief the app was built from |
| `docs/03-test-plan.md` | Scope, approach, severity scale, exit criteria, open questions for the product owner |
| `docs/04-test-cases.md` | Every check with its baseline and final result |
| `docs/05-defect-log.md` | 29 defects with steps, expected and actual results, impact, evidence |
| `docs/06-test-summary-report.md` | Metrics, recommendation, limits, and an honest account of my own mistakes |
| `app/` | The Flask app (employees, leave, end of service, Iqama report, roles, JSON API) |
| `tests/` | pytest and Playwright checks: `unit/`, `api/`, `ui/` |
| `results/` | Saved runs: `baseline.json`, `final.json`, `metrics.json` |
| `tools/` | Scripts that build the reports and the printable pages from the saved runs |

## Run the app

Needs Python 3.12 and Windows with Microsoft Edge for the browser tests.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run.py            # http://127.0.0.1:5000
```

Demo logins (localhost only): `admin`, `hr`, `manager`, `employee`, `employee2`. Password for all: `Passw0rd!`.

## Run the tests

```powershell
pytest                   # all 142 checks, about 40 seconds
pytest tests/unit        # calculations only
```

On macOS or Linux, change `channel="msedge"` in `tests/conftest.py` to Chromium and run `playwright install chromium`.

## See the before and after yourself

```powershell
git checkout v1.0-qa-baseline     # original app + the 129 baseline checks
pytest                            # 41 fail
git checkout v1.1-qa-fixed        # fixed app + 142 checks
pytest                            # all pass
```

The fix history is in `git log`: each fix commit lists the defects it closes in a `Fixes:` line.

## How the numbers are produced

`tools/build_reports.py` builds the test-case list, defect log and summary from `results/*.json` and `docs/defects.json`, so no figure is typed by hand. `tools/build_field_note.py` builds the one-page summary; its chart is drawn from `app/rules.py` and checked against it.

## Known limits

- Rules R1-R10 come from official summary pages, not the full Labor Law text. Rule R5 (resignation at 10+ years pays the full award) is an assumption.
- Not covered: load testing, penetration testing beyond basic checks, other browsers, Hijri dates, payroll, GOSI.
- The login limit is in memory on one process. Serve over HTTPS (`HR_COOKIE_SECURE=1`) before any real use.
