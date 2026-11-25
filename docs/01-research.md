# 01 – Research: where HR software in Saudi Arabia tends to break

Research date: 25 Nov 2026. Purpose: decide what a QA engineer should test first in a Saudi HR system, and which rules can safely be used as a test oracle.

> This is QA research, not legal advice. Statutory rules were taken from official Ministry of Human Resources and Social Development (HRSD) pages where possible. Anything that came only from law-firm or vendor summaries is labelled as such, and anything the sources disagree on was left out of the demo.

## 1. Method and confidence levels

| Level | Meaning |
|---|---|
| **A – Official page read** | The full page was fetched and read (HRSD knowledge-centre pages). |
| **B – Secondary page read** | A law-firm summary was fetched and read in full. |
| **C – Search result only** | Only the search-result summary was seen; the page itself was not opened. Treated as a lead, not a fact. |

## 2. Problem areas ranked by risk

Risk = how likely the area is to be wrong × how costly a mistake is for an employer or employee.

| # | Area | What goes wrong | Evidence | Level |
|---|---|---|---|---|
| 1 | **Statutory calculations** (end-of-service award, annual leave) | Tiers, thresholds and partial years are easy to get wrong; a wrong figure is a wrong payout. The rules also change (2025 Labor Law amendments), so a system needs updating, not just building. | HRSD end-of-service and annual-leave pages; K&S and RÖDL summaries of the 2025 amendments | A / B |
| 2 | **Cross-system consistency** (Qiwa contract, Mudad/WPS payroll, GOSI) | A wage that differs between the contract, the payroll file and GOSI can trigger violations. Mid-month joiners and leavers, wrong ID numbers or IBANs, and salary changes that never reach the labour system are the commonly reported causes. | Morgan Lewis and Vialto notes on the Qiwa wage clause; Saudi Gazette and Gulf News on Mudad alerts (delays over 20 days, deductions above 50% of wage, unreasonable basic wage) | C (some vendor-written) |
| 3 | **Rates that change by date** (GOSI) | Contribution rates differ by when the employee joined and step up each year. Time-dependent rules are a classic source of defects. Sources disagree on the schedule, so it is not used here. | Oracle, Zoho, Payspace, Teamed search results | C |
| 4 | **Arabic text and dates** | Right-to-left layout bugs, Hijri/Gregorian and Umm al-Qura differences between browsers and libraries, and Arabic search that fails on spelling variants (for example أ vs ا). The search-variant risk is a general Arabic text-processing risk and a QA hypothesis, not a sourced Saudi finding. | Adobe React Spectrum RTL time-layout report; a self-published ICU/Umm al-Qura accuracy note | C |
| 5 | **Privacy and access control** (PDPL) | Employers are data controllers for employee data. Role-based access, consent tracking and a documented retention schedule are the practical controls. The 72-hour breach-notification figure comes from consultancy material. | CMS, Al Tamimi, PwC and RSM summaries | C |
| 6 | **Work week and holidays** | Friday is the statutory weekly rest day; a Friday–Saturday weekend is company policy, not law. Holidays that fall on rest days, and the Ramadan reduction for Muslim workers, need configuration rather than hard-coding. | HRSD working-hours page (A); law-firm weekly-rest note (C) | A / C |
| 7 | **Identity data** | A Saudi ID or Iqama number is 10 digits: first digit 1 for citizens, 2 for residents. An expired Iqama has real consequences for the employee and the employer. | SAMA rulebook (search result) | C |

## 3. Rules used as the test oracle in the demo

These are the rules the automated tests check. Each was found on an official page that was read in full, except where marked.

| ID | Rule | Source |
|---|---|---|
| R1 | End-of-service award = half a month's wage for each of the first five years, plus one month's wage for each later year. | HRSD end-of-service page (A) |
| R2 | Partial years count in proportion to the time worked. | HRSD end-of-service page (A) |
| R3 | The wage used is the last wage: the basic wage plus other due increases, not basic alone. Parties may agree to exclude some variable components. | HRSD end-of-service page (A) |
| R4 | On resignation: under 2 years of service gives no award; 2 years up to 5 gives one third; more than 5 years and under 10 gives two thirds. | HRSD end-of-service page (A) |
| R5 | On resignation, 10 years or more gives the full award. **The HRSD page is silent on this.** Secondary sources say full. Used as an assumption. | Law-firm and calculator summaries from search (C) |
| R6 | A female worker who leaves within 6 months of marriage or 3 months of childbirth, or any worker who leaves because of force majeure, gets the full award. | HRSD end-of-service page (A) |
| R7 | Annual leave is at least 21 days, rising to at least 30 days after 5 consecutive years with the same employer. It cannot be waived or paid out in cash during service. Unused leave is paid on leaving. | HRSD annual-leave page (A) |
| R8 | Working hours: at most 8 per day (daily standard) or 48 per week (weekly standard). In Ramadan, at most 6 per day or 36 per week for Muslims. | HRSD working-hours page, Article 98 (A) |
| R9 | Overtime pays the hourly wage plus 50% of the basic wage. Paid compensatory leave may replace it if the worker agrees. | HRSD working-hours page, Article 107 (A); K&S and RÖDL (B) |
| R10 | Saudi ID or Iqama number: 10 digits; starts with 1 for citizens, 2 for residents. | SAMA rulebook (C) |

## 4. Deliberately left out of the demo

| Topic | Why it was left out |
|---|---|
| Sick-leave pay tiers | Sources conflict (75% vs one third vs "4/3"), and the official pages that were read do not cover it. |
| GOSI rates and step-ups | Sources conflict and rates change by joining date. Listed as a risk (area 3), not tested. |
| Payment deadline for the end-of-service award in days | The official page says only that it is paid at the end of the contract. Secondary sources give one or two weeks. |
| Whether unpaid leave counts toward service | Not stated on the official pages. |
| Whether annual-leave days are calendar or working days | Not stated on the official page. The demo makes this a documented product decision (working days) and the test plan records it as an open question for the product owner. |
| Article numbers (84, 85, 87, 88, 109, 117) | The HRSD summary pages are unnumbered. Article numbers come from secondary sources and are not used as proof. |
| 2025 amendment details (probation 180 days, notice 30/60 days, maternity 12 weeks) | Two law-firm summaries agree on these, but neither the Legal Gazette nor the official regulations were read. Not needed for the demo's features. |

## 5. What this research tells a QA engineer to do

1. Test **calculations at their boundaries** first (exactly 2, 5 and 10 years; partial years; leap years), because money depends on them.
2. Test **who can see what**, because salary and ID data are sensitive and the privacy law makes the employer responsible.
3. Test **Arabic end to end**: entry, display, search and sorting, not just that the characters are stored.
4. Treat **unclear requirements as defects** too. Where the law is silent or sources conflict, raise a question for the product owner instead of guessing.
5. Re-run regression whenever a rule changes, because several of these rules did change in 2025.

## 6. Sources

Official (read in full):
- HRSD, End-of-Service Award Regulations: https://hrsd.gov.sa/en/knowledge-centre/articles/317
- HRSD, Annual Leave: https://hrsd.gov.sa/en/knowledge-centre/articles/321
- HRSD, Actually Working Hours: https://hrsd.gov.sa/en/knowledge-centre/articles/312

Law-firm summaries (read in full):
- King & Spalding, Amendments to the Saudi Labor Law approved (Sep 2024): https://www.kslaw.com/news-and-insights/amendments-to-the-saudi-labor-law-approved
- RÖDL, Saudi labor law 2025: https://www.roedl.com/en/insights/saudi-arabia-labor-law-amendments-impact/

Search results only (not opened; leads, not facts):
- Saudi Gazette on Mudad alerts: https://saudigazette.com.sa/article/654131/SAUDI-ARABIA/Unreasonable-wages-and-salary-delays-to-trigger-alerts-inspections-in-Saudi-Arabia
- Morgan Lewis on Qiwa contract enhancements: https://www.morganlewis.com/blogs/shiftingsandsoflaborlaw/2025/12/employment-contract-enhancements-in-the-kingdom-of-saudi-arabia
- GOSI summaries: https://docs.oracle.com/en/cloud/saas/readiness/hcm/25b/payr-25b/25B-payroll-wn-f37393.htm and https://www.teamed.global/gulf-employment-law/saudi-gosi-and-2025-amendments
- PDPL summaries: https://cms.law/en/omn/legal-updates/one-year-anniversary-saudi-personal-data-protection-law and https://www.tamimi.com/news/saudi-arabias-new-personal-data-protection-law-key-considerations-for-employers/
- SAMA rulebook on the national ID format: https://rulebook.sama.gov.sa/en/node/2420
- Adobe React Spectrum on RTL date/time: https://react-spectrum.adobe.com/blog/rtl-date-time.html
