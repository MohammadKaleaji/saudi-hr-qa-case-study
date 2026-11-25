# 06 – Test summary report: SimpleHR KSA

**Builds tested:** v1.0 baseline (`v1.0-baseline-1-g28cec54`), then v1.1 after fixes (`v1.0-qa-baseline-7-g7cfbedb`).
**Date:** 26 Nov 2026. **Environment:** localhost, Microsoft Edge (headless), fixed clock 25 Nov 2026.

## 1. Recommendation

**v1.0 should not have been released.** It had 7 High-severity defects: wrong end-of-service and leave amounts, no ID validation, no login or cross-site protection, and a broken edit page.

**v1.1 is ready for a pilot with HR, on these conditions:**
1. The product owner answers the open questions Q1-Q5 in `03-test-plan.md` (leave day counting, over-balance requests, year-end split, unpaid leave and service, resignation at 10+ years).
2. HR or legal advice confirms rules R1-R10 against the full Labor Law text. They were taken from official summary pages, not from the Law itself.
3. Before real data is used: HTTPS, a shared login throttle (the current one is in memory on one process), and an audit log of who viewed or changed salary data. None of these were in the brief.

## 2. Results in numbers

| | v1.0 baseline | v1.1 after fixes |
|---|---|---|
| Automated checks run | 129 | 142 |
| Passed | 88 (68.2%) | 142 (100.0%) |
| Failed | 41 | 0 |

- 41 failing checks at baseline came from **27 distinct defects** (one root cause can break several checks).
- 2 more defects were found afterwards: BUG-028 (edit page crash) and BUG-029 (calculator result unclear). The checks that found them were added during the fixes, so they are not in the baseline count. Total: **29 defects**.
- 13 regression and guard checks were added with the fixes.
- All 29 defects are fixed and verified by a passing check. 0 are open.

### Defects by severity

| Critical | High | Medium | Low |
|---|---|---|---|
| 0 | 7 | 11 | 11 |

No Critical defect was found. Nothing exposed another employee's salary or data.

### Defects by area

| Area | Defects |
|---|---|
| Leave | 7 |
| Employee records | 7 |
| Security | 4 |
| End of service | 3 |
| Robustness | 3 |
| Usability | 3 |
| Arabic and search | 2 |

### Where the baseline checks found problems

| Layer | Checks | Failed at baseline |
|---|---|---|
| Unit | 29 | 4 |
| API | 87 | 33 |
| Browser | 13 | 4 |

### How defects were found

| Method | Defects |
|---|---|
| Automated tests | 18 |
| Exploratory | 9 |
| Fix verification / evidence review | 2 |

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
