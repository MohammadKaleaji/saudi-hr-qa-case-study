# 03 – Test plan: SimpleHR KSA

**Version under test:** v1.0-baseline (git tag). **Tester:** QA. **Test date:** 26 Nov 2026.

## 1. Objective

Find out whether SimpleHR KSA v1.0 is safe to release to a Saudi company. "Safe" means three things:
1. It does what the product brief says.
2. It follows the Saudi rules in `01-research.md` where it touches them (end-of-service award, annual leave, ID format, Iqama tracking).
3. It protects employee data and handles Arabic text correctly.

## 2. Scope

| In scope | Out of scope |
|---|---|
| Employee records and validation | Payroll, GOSI, attendance (not built) |
| Search in English and Arabic | Hijri calendar (not built) |
| Annual leave: request, balance, approval | Load and stress testing |
| End-of-service calculator | Penetration testing beyond basic web checks |
| Iqama expiry report | Email or notification features (not built) |
| Roles and access control | Browsers other than Microsoft Edge |
| Basic web security, Arabic display, small screens | |

## 3. Test basis (oracle)

Expected results come from, in this order: (1) the Saudi rules R1–R10 in `01-research.md`; (2) the product brief; (3) standard web-security and usability practice. Where the sources are silent or conflict, the test plan records an **open question** and does not guess.

## 4. Approach

1. **Risk-based.** Areas where a mistake costs money or exposes personal data are tested first and deepest: end-of-service, leave entitlement, access control.
2. **Techniques.** Boundary-value analysis (2, 5 and 10 years of service; day before and day after), equivalence classes (roles, nationality, reasons), state-transition testing (leave: pending, approved, rejected), decision tables (resignation tiers), and error guessing (Arabic spelling variants, Arabic-Indic digits, duplicate submissions).
3. **Layers.** Unit tests on calculations, API tests on rules and permissions, UI tests in a real browser (Microsoft Edge, driven by Playwright) for end-to-end flows and display.
4. **Exploratory sessions.** Time-boxed charters on top of the scripted tests (see section 8).
5. **Automation.** pytest and Playwright (Python). Every scripted test has an ID, the rule it checks, and one clear expected result. Results are saved as JSON so runs can be compared.

## 5. Environment

| Item | Value |
|---|---|
| App | Flask + SQLite, localhost only, fictional data |
| Clock | Fixed to 25 Nov 2026 with `HR_FAKE_TODAY` so date results are repeatable |
| Browser | Microsoft Edge (Chromium), headless |
| Tools | Python 3.12, pytest, Playwright, requests |
| Data | A fresh database for each test file |

## 6. Entry and exit criteria

- **Entry:** build runs; smoke check passes (login, list, one calculation).
- **Exit (release recommendation):** no open Critical or High defects; no open Medium defect in end-of-service, leave entitlement or access control; every fixed defect has a passing regression test; the full suite passes.

## 7. Severity scale

| Severity | Meaning in an HR system |
|---|---|
| Critical | Wrong legally-required payout at scale, or personal or salary data exposed to the wrong people |
| High | Wrong legal entitlement or payout in a specific case; security control missing that enables abuse |
| Medium | Business rule broken or data quality lost, with a workaround |
| Low | Cosmetic, display, or hardening issue with little immediate impact |

## 8. Exploratory charters

| ID | Charter |
|---|---|
| EX-1 | Explore leave requests around weekends, month ends and the year end; look for wrong day counts. |
| EX-2 | Explore Arabic input, display and search; look for spelling-variant and direction problems. |
| EX-3 | Explore each role's screens and URLs; look for data or actions the role should not reach. |
| EX-4 | Explore the end-of-service calculator at tier boundaries and with unusual dates. |

## 9. Open questions for the product owner

| # | Question | Why it matters |
|---|---|---|
| Q1 | Are annual-leave days calendar days or working days? | The official page read does not say. The brief assumes working days. |
| Q2 | Should a leave request above the remaining balance be blocked, or allowed as unpaid leave? | Decides the expected result of the balance test. |
| Q3 | How should leave that crosses 31 December be split between years? | v1.0 charges it all to the start year. |
| Q4 | Does unpaid leave count toward length of service for end-of-service? | Not stated on the official pages. |
| Q5 | Resignation at 10 or more years: is the award the full amount? | Official page is silent; secondary sources say yes (assumption R5). |

## 10. Risks to the test effort

- The Saudi rules were read from summaries on official pages, not from the full Law text. Rule-based tests should be re-confirmed by HR or legal advice before a real release.
- The 2025 Labor Law amendments are summarised by two law firms that agree on the points used here, but the primary text was not read.
