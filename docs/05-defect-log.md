# 05 – Defect log

29 defects: 27 found by the baseline run and 2 found afterwards (while verifying fixes). 29 fixed and verified by a passing test; 0 open.

Severity: Critical 0, High 7, Medium 11, Low 11. See `03-test-plan.md` for the scale.

| ID | Severity | Area | Defect | Found by | Status | Fixed in |
|---|---|---|---|---|---|---|
| BUG-002 | High | End of service | Resignation at exactly 5 years pays two thirds instead of one third | Automated (boundary analysis) | Fixed and verified | 8995b24 |
| BUG-003 | High | End of service | Calculator has no full-award exceptions (force majeure, marriage or childbirth) | Automated (requirements review) | Fixed and verified | 8995b24 |
| BUG-004 | High | Leave | Annual leave is always 21 days; employees with 5+ years should get 30 | Automated (requirements review) | Fixed and verified | caea09e |
| BUG-011 | High | Employee records | ID and Iqama numbers are not validated (length, digits, prefix vs nationality) | Automated (equivalence classes) | Fixed and verified | 0279e75 |
| BUG-022 | High | Security | No limit on login attempts | Automated (security) | Fixed and verified | 6983001 |
| BUG-023 | High | Security | State-changing requests are accepted from another website (no CSRF protection) | Automated (security) | Fixed and verified | 6983001 |
| BUG-028 | High | Employee records | The Edit employee page crashes (HTTP 500) for HR | Fix verification (a coverage gap in the baseline suite: no baseline test opened this page) | Fixed and verified | 357f4e9 |
| BUG-001 | Medium | End of service | Years of service use days divided by 365, so leap days inflate the end-of-service award | Automated (boundary analysis) | Fixed and verified | 8995b24 |
| BUG-006 | Medium | Leave | Overlapping leave requests are accepted | Exploratory EX-1 | Fixed and verified | caea09e |
| BUG-007 | Medium | Leave | A request far above the remaining balance is accepted | Automated (boundary analysis) | Fixed and verified | caea09e |
| BUG-008 | Medium | Leave | HR can approve their own leave request | Exploratory EX-3 | Fixed and verified | caea09e |
| BUG-009 | Medium | Leave | An approved decision can be reversed to rejected (and the reverse) | Exploratory EX-1 (state transitions) | Fixed and verified | caea09e |
| BUG-012 | Medium | Employee records | Arabic-Indic digits in an ID are stored as typed | Exploratory EX-2 | Fixed and verified | 0279e75 |
| BUG-013 | Medium | Employee records | Two employees can share the same ID number | Automated (error guessing) | Fixed and verified | 0279e75 |
| BUG-014 | Medium | Employee records | A negative salary is accepted | Automated (boundary analysis) | Fixed and verified | 0279e75 |
| BUG-016 | Medium | Employee records | A non-Saudi can be saved without an Iqama expiry date | Automated (risk analysis) | Fixed and verified | 0279e75 |
| BUG-017 | Medium | Arabic and search | Arabic search fails on common spelling variants | Exploratory EX-2 | Fixed and verified | 0279e75 |
| BUG-018 | Medium | Robustness | Salary 'nan' crashes the server; 'inf' and '-inf' are stored | Exploratory EX-4 | Fixed and verified | 0279e75 |
| BUG-005 | Low | Leave | A request with zero working days is accepted | Automated (equivalence classes) | Fixed and verified | caea09e |
| BUG-010 | Low | Leave | Leave can start before the employee's hire date | Exploratory EX-4 | Fixed and verified | caea09e |
| BUG-015 | Low | Employee records | A line manager ID that does not exist is accepted | Automated (error guessing) | Fixed and verified | 0279e75 |
| BUG-019 | Low | Robustness | No length limit on names | Exploratory EX-4 | Fixed and verified | 0279e75 |
| BUG-020 | Low | Robustness | Malformed requests cause server errors (500) | Exploratory EX-4 | Fixed and verified | 0279e75 |
| BUG-021 | Low | Usability | Raw Python error messages are shown to users | Automated (usability) | Fixed and verified | 0279e75 |
| BUG-024 | Low | Security | Session cookie has no SameSite setting | Automated (security) | Fixed and verified | 6983001 |
| BUG-025 | Low | Security | Missing basic security headers | Automated (security) | Fixed and verified | 6983001 |
| BUG-026 | Low | Arabic and search | Arabic text is displayed left-to-right | Automated (i18n) | Fixed and verified | c98550a |
| BUG-027 | Low | Usability | Employee list needs sideways scrolling on a phone | Automated (responsive) | Fixed and verified | c98550a |
| BUG-029 | Low | Usability | The end-of-service result does not say which reason or date it is for, and the form resets | Evidence review (spotted while capturing the after-fix screenshot of BUG-003) | Fixed and verified | 7cfbedb |

## Details

### BUG-001 – Years of service use days divided by 365, so leap days inflate the end-of-service award

- **Severity:** Medium   **Area:** End of service   **Status:** Fixed and verified in commit `8995b24`
- **Found by:** Automated (boundary analysis)   **Checks:** TC-EOS-02
- **Steps:** Employee hired 1 Mar 2019, last day 1 Mar 2022 (exactly 3 years), wage 10,000 SAR, reason: termination.
- **Expected:** 15,000.00 SAR (3 years x 5,000).
- **Actual:** 15,013.70 SAR. Also 35,054.79 instead of 35,000.00 (6 years) and 75,082.19 instead of 75,000.00 (10 years).
- **Impact:** Every employee whose service spans a 29 February is overpaid by roughly one day's worth per leap day. The error is small but systematic, and it shows up in any audit of exact-anniversary cases.
- **Fix:** fix(eos): count service by anniversaries, fix 5-year tier edge, add full-award reasons

### BUG-002 – Resignation at exactly 5 years pays two thirds instead of one third

- **Severity:** High   **Area:** End of service   **Status:** Fixed and verified in commit `8995b24`
- **Found by:** Automated (boundary analysis)   **Checks:** TC-EOS-17
- **Steps:** Employee hired 1 Jan 2021 resigns on 1 Jan 2026 (exactly 5 years), wage 10,000 SAR.
- **Expected:** 8,333.33 SAR. Rule R4: 2 years up to 5 years pays one third of the 25,000 award.
- **Actual:** 16,684.93 SAR (two-thirds band). The tier test is 'under 5 years', and years come out as 5.0027 because of BUG-001.
- **Impact:** The employee is paid about double at the tier boundary. A wrong legal payout at a specific, predictable date.
- **Fix:** fix(eos): count service by anniversaries, fix 5-year tier edge, add full-award reasons

### BUG-003 – Calculator has no full-award exceptions (force majeure, marriage or childbirth)

- **Severity:** High   **Area:** End of service   **Status:** Fixed and verified in commit `8995b24`
- **Found by:** Automated (requirements review)   **Checks:** TC-UI-06
- **Steps:** Log in as HR and open End of service. Look at the Reason list.
- **Expected:** Options for leaving because of force majeure, and for a woman leaving within 6 months of marriage or 3 months of childbirth. Rule R6: these get the full award even on resignation.
- **Actual:** Only 'Termination by employer', 'Contract ended' and 'Resignation'. A qualifying resignation is reduced to one third or two thirds, or to zero under 2 years.
- **Impact:** HR is shown an amount that is too low for protected cases. A requirement gap: the brief did not mention these cases, but the Labor Law does.
- **Evidence:** ![BUG-003 before](evidence/BUG-003-before.png) ![BUG-003 after](evidence/BUG-003-after.png)
- **Fix:** fix(eos): count service by anniversaries, fix 5-year tier edge, add full-award reasons

### BUG-004 – Annual leave is always 21 days; employees with 5+ years should get 30

- **Severity:** High   **Area:** Leave   **Status:** Fixed and verified in commit `caea09e`
- **Found by:** Automated (requirements review)   **Checks:** TC-LVE-05, TC-LVE-07
- **Steps:** GET /api/leave/balance/4 (Khalid, hired Feb 2020, 6 years of service). Also an employee hired 24 Nov 2021 (5 years and 1 day on 25 Nov 2026).
- **Expected:** entitlement = 30 (rule R7).
- **Actual:** entitlement = 21 for both.
- **Impact:** Long-serving employees are under-entitled by 9 days a year. Another requirement gap: the brief said 21 days only.
- **Fix:** fix(leave): entitlement by service, overlap/balance/zero-day checks, approval rules

### BUG-005 – A request with zero working days is accepted

- **Severity:** Low   **Area:** Leave   **Status:** Fixed and verified in commit `caea09e`
- **Found by:** Automated (equivalence classes)   **Checks:** TC-LVE-11
- **Steps:** As an employee, request leave from Friday 5 Mar 2027 to Saturday 6 Mar 2027.
- **Expected:** Rejected with a clear message (no working days).
- **Actual:** HTTP 201: saved as a pending request for 0 days.
- **Impact:** Clutters the manager's approvals with empty requests.
- **Fix:** fix(leave): entitlement by service, overlap/balance/zero-day checks, approval rules

### BUG-006 – Overlapping leave requests are accepted

- **Severity:** Medium   **Area:** Leave   **Status:** Fixed and verified in commit `caea09e`
- **Found by:** Exploratory EX-1   **Checks:** TC-LVE-12
- **Steps:** As the same employee, request 4-8 Apr 2027, then 6-10 Apr 2027.
- **Expected:** The second request is rejected.
- **Actual:** Both saved (HTTP 201 twice).
- **Impact:** The same days can be deducted twice, or the same absence approved twice, so balances stop being trustworthy.
- **Fix:** fix(leave): entitlement by service, overlap/balance/zero-day checks, approval rules

### BUG-007 – A request far above the remaining balance is accepted

- **Severity:** Medium   **Area:** Leave   **Status:** Fixed and verified in commit `caea09e`
- **Found by:** Automated (boundary analysis)   **Checks:** TC-LVE-13
- **Steps:** As an employee with 21 days, request 2 May 2027 to 22 Jul 2027 (60 working days).
- **Expected:** Rejected, or clearly flagged as unpaid leave. Open question Q2 for the product owner.
- **Actual:** HTTP 201: saved as pending.
- **Impact:** Managers can approve leave the employee is not entitled to, and annual leave cannot be paid out in cash during service (R7), so the balance must stay meaningful.
- **Fix:** fix(leave): entitlement by service, overlap/balance/zero-day checks, approval rules

### BUG-008 – HR can approve their own leave request

- **Severity:** Medium   **Area:** Leave   **Status:** Fixed and verified in commit `caea09e`
- **Found by:** Exploratory EX-3   **Checks:** TC-LVE-20
- **Steps:** Log in as HR (Noura), request leave, then approve that same request.
- **Expected:** Refused: nobody approves their own request.
- **Actual:** HTTP 200: approved by the requester.
- **Impact:** No separation of duties. A normal control in any HR or payroll process.
- **Fix:** fix(leave): entitlement by service, overlap/balance/zero-day checks, approval rules

### BUG-009 – An approved decision can be reversed to rejected (and the reverse)

- **Severity:** Medium   **Area:** Leave   **Status:** Fixed and verified in commit `caea09e`
- **Found by:** Exploratory EX-1 (state transitions)   **Checks:** TC-LVE-21
- **Steps:** Manager approves a request, then sends decision 'rejected' for the same request.
- **Expected:** Refused: a decided request is final.
- **Actual:** HTTP 200: status changes from approved to rejected.
- **Impact:** The balance and the audit trail change after the fact, and the employee may already be on leave.
- **Fix:** fix(leave): entitlement by service, overlap/balance/zero-day checks, approval rules

### BUG-010 – Leave can start before the employee's hire date

- **Severity:** Low   **Area:** Leave   **Status:** Fixed and verified in commit `caea09e`
- **Found by:** Exploratory EX-4   **Checks:** TC-EXP-03
- **Steps:** As Mariam (hired 1 May 2023), request 1-5 Jan 2023.
- **Expected:** Rejected.
- **Actual:** HTTP 201: saved.
- **Impact:** Impossible data in the leave history.
- **Fix:** fix(leave): entitlement by service, overlap/balance/zero-day checks, approval rules

### BUG-011 – ID and Iqama numbers are not validated (length, digits, prefix vs nationality)

- **Severity:** High   **Area:** Employee records   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Automated (equivalence classes)   **Checks:** TC-EMP-06, TC-EMP-07, TC-EMP-08
- **Steps:** As HR, create employees with ID 123456789 (9 digits), 12345678901 (11), 10123ABCDE (letters), '1012 345678' (space), a citizen starting with 2, and a resident starting with 1.
- **Expected:** All rejected. Rule R10: 10 digits; 1 = citizen, 2 = resident.
- **Actual:** All six saved (HTTP 201).
- **Impact:** Identity data feeds Qiwa, GOSI and Mudad matching. Research area 2 lists wrong ID numbers as a common cause of failed transfers and violations.
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-012 – Arabic-Indic digits in an ID are stored as typed

- **Severity:** Medium   **Area:** Employee records   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Exploratory EX-2   **Checks:** TC-EMP-09
- **Steps:** Create an employee with ID ١٠١٢٣٤٥٦٧٩١ (typed with Arabic-Indic digits).
- **Expected:** Converted to 1012345691 or rejected with a clear message.
- **Actual:** Saved as the Arabic-Indic digits, which will not match any system that uses 0-9.
- **Impact:** Silent mismatches in later lookups and exports. Common when HR staff type with an Arabic keyboard.
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-013 – Two employees can share the same ID number

- **Severity:** Medium   **Area:** Employee records   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Automated (error guessing)   **Checks:** TC-EMP-10
- **Steps:** Create two employees with the same ID.
- **Expected:** The second is rejected (HTTP 400 or 409).
- **Actual:** Both saved (HTTP 201).
- **Impact:** Duplicate people in the register; wrong end-of-service or leave attached to the wrong record.
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-014 – A negative salary is accepted

- **Severity:** Medium   **Area:** Employee records   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Automated (boundary analysis)   **Checks:** TC-EMP-11
- **Steps:** Create an employee with basic salary -5000.
- **Expected:** Rejected.
- **Actual:** HTTP 201: saved.
- **Impact:** A negative wage produces a negative end-of-service award.
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-015 – A line manager ID that does not exist is accepted

- **Severity:** Low   **Area:** Employee records   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Automated (error guessing)   **Checks:** TC-EMP-12
- **Steps:** Create an employee with manager_id 9999.
- **Expected:** Rejected.
- **Actual:** HTTP 201: saved.
- **Impact:** Leave requests of that employee have no approver.
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-016 – A non-Saudi can be saved without an Iqama expiry date

- **Severity:** Medium   **Area:** Employee records   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Automated (risk analysis)   **Checks:** TC-EMP-13
- **Steps:** Create a non-Saudi employee with no Iqama expiry.
- **Expected:** Rejected: the expiry is needed for the expiry report.
- **Actual:** HTTP 201: saved. The employee never appears in the Iqama expiry report.
- **Impact:** A silent compliance gap: an expired Iqama goes unnoticed.
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-017 – Arabic search fails on common spelling variants

- **Severity:** Medium   **Area:** Arabic and search   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Exploratory EX-2   **Checks:** TC-SRC-06
- **Steps:** Search for 'احمد' (stored: أحمد), 'نوره' (stored: نورة), and 'عُمَر' typed with vowel marks (stored: عمر).
- **Expected:** Each finds the person.
- **Actual:** No results for all three.
- **Impact:** HR cannot find people with a different but equally correct spelling. Research area 4.
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-018 – Salary 'nan' crashes the server; 'inf' and '-inf' are stored

- **Severity:** Medium   **Area:** Robustness   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Exploratory EX-4   **Checks:** TC-EXP-01
- **Steps:** Create an employee with basic_salary set to nan, inf or -inf.
- **Expected:** HTTP 400.
- **Actual:** 'nan': HTTP 500 (server error). 'inf' and '-inf': HTTP 201, stored.
- **Impact:** A crash from user input, and infinite values that break every later calculation.
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-019 – No length limit on names

- **Severity:** Low   **Area:** Robustness   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Exploratory EX-4   **Checks:** TC-EXP-02
- **Steps:** Create an employee with a 10,000-character English name.
- **Expected:** Rejected.
- **Actual:** HTTP 201: saved.
- **Impact:** Breaks page layouts and exports.
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-020 – Malformed requests cause server errors (500)

- **Severity:** Low   **Area:** Robustness   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Exploratory EX-4   **Checks:** TC-EXP-04, TC-EXP-05, TC-EXP-06
- **Steps:** Send a JSON list instead of an object to /api/employees; request /api/employees/99999999999999999999; send employee_id as a list to /api/eos.
- **Expected:** A 4xx answer each time.
- **Actual:** HTTP 500 each time.
- **Impact:** Crashes on bad input hide real faults in logs and give attackers information.
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-021 – Raw Python error messages are shown to users

- **Severity:** Low   **Area:** Usability   **Status:** Fixed and verified in commit `0279e75`
- **Found by:** Automated (usability)   **Checks:** TC-UI-09
- **Steps:** On Add employee, type 'abc' as the basic salary and save.
- **Expected:** A plain message such as 'Basic salary must be a number'.
- **Actual:** "could not convert string to float: 'abc'". Bad dates show "time data ... does not match format".
- **Impact:** Confusing to HR staff and reveals internal details.
- **Evidence:** ![BUG-021 before](evidence/BUG-021-before.png) ![BUG-021 after](evidence/BUG-021-after.png)
- **Fix:** fix(records): validate IDs, salaries and references; normalise Arabic; stop crashes

### BUG-022 – No limit on login attempts

- **Severity:** High   **Area:** Security   **Status:** Fixed and verified in commit `6983001`
- **Found by:** Automated (security)   **Checks:** TC-SEC-07
- **Steps:** Send 15 wrong passwords for the HR account in a row.
- **Expected:** Blocked or slowed (HTTP 429) after a few attempts.
- **Actual:** All 15 answered HTTP 401; no limit.
- **Impact:** HR accounts can be guessed at machine speed. They open salary and identity data, which the Saudi data protection law makes the employer responsible for.
- **Fix:** fix(security): login throttling, cross-site write check, SameSite cookie, headers

### BUG-023 – State-changing requests are accepted from another website (no CSRF protection)

- **Severity:** High   **Area:** Security   **Status:** Fixed and verified in commit `6983001`
- **Found by:** Automated (security)   **Checks:** TC-SEC-03
- **Steps:** As a logged-in manager, POST /leave/<id>/approve with the header Origin: http://evil.example.
- **Expected:** Refused (HTTP 400 or 403).
- **Actual:** HTTP 302: the approval went through.
- **Impact:** A manager who visits a malicious page can have leave approved without knowing.
- **Fix:** fix(security): login throttling, cross-site write check, SameSite cookie, headers

### BUG-024 – Session cookie has no SameSite setting

- **Severity:** Low   **Area:** Security   **Status:** Fixed and verified in commit `6983001`
- **Found by:** Automated (security)   **Checks:** TC-SEC-02
- **Steps:** Log in and read the Set-Cookie header.
- **Expected:** HttpOnly and SameSite present.
- **Actual:** session=...; HttpOnly; Path=/ (no SameSite).
- **Impact:** Removes a cheap extra defence against cross-site requests (see BUG-023).
- **Fix:** fix(security): login throttling, cross-site write check, SameSite cookie, headers

### BUG-025 – Missing basic security headers

- **Severity:** Low   **Area:** Security   **Status:** Fixed and verified in commit `6983001`
- **Found by:** Automated (security)   **Checks:** TC-SEC-04
- **Steps:** GET /login and read the response headers.
- **Expected:** X-Content-Type-Options: nosniff, and clickjacking protection (X-Frame-Options or CSP frame-ancestors).
- **Actual:** Neither header is sent.
- **Impact:** Hardening gap; the pages can be framed by another site.
- **Fix:** fix(security): login throttling, cross-site write check, SameSite cookie, headers

### BUG-026 – Arabic text is displayed left-to-right

- **Severity:** Low   **Area:** Arabic and search   **Status:** Fixed and verified in commit `c98550a`
- **Found by:** Automated (i18n)   **Checks:** TC-UI-08
- **Steps:** Open an employee page and check the direction of the Arabic name.
- **Expected:** Right-to-left (or automatic) direction for Arabic text.
- **Actual:** Computed direction is 'ltr'.
- **Impact:** Names that mix Arabic, digits or punctuation can render in the wrong order.
- **Evidence:** ![BUG-026 before](evidence/BUG-026-before.png) ![BUG-026 after](evidence/BUG-026-after.png)
- **Fix:** fix(ui): right-to-left Arabic names and tables that scroll on small screens

### BUG-027 – Employee list needs sideways scrolling on a phone

- **Severity:** Low   **Area:** Usability   **Status:** Fixed and verified in commit `c98550a`
- **Found by:** Automated (responsive)   **Checks:** TC-UI-11
- **Steps:** Open the employee list at 375 px width.
- **Expected:** No horizontal scroll.
- **Actual:** The page is 117 px wider than the screen; the Add employee button is cut off.
- **Impact:** HR staff and managers use phones.
- **Evidence:** ![BUG-027 before](evidence/BUG-027-before.png) ![BUG-027 after](evidence/BUG-027-after.png)
- **Fix:** fix(ui): right-to-left Arabic names and tables that scroll on small screens

### BUG-028 – The Edit employee page crashes (HTTP 500) for HR

- **Severity:** High   **Area:** Employee records   **Status:** Fixed and verified in commit `357f4e9`
- **Found by:** Fix verification (a coverage gap in the baseline suite: no baseline test opened this page)   **Checks:** TC-UI-14, TC-UI-15
- **Steps:** Log in as HR and open /employees/3/edit.
- **Expected:** The form opens with the employee's current values, so HR can edit and save.
- **Actual:** HTTP 500 ("'sqlite3.Row object' has no attribute 'get'"). Confirmed on the unchanged v1.0 tag as well.
- **Impact:** The brief says HR adds and edits employees. Editing was impossible, with no workaround. Found when a guard test for the new duplicate-ID check could not open the page.
- **Fix:** fix(records): edit page crashed for HR (BUG-028)

### BUG-029 – The end-of-service result does not say which reason or date it is for, and the form resets

- **Severity:** Low   **Area:** Usability   **Status:** Fixed and verified in commit `7cfbedb`
- **Found by:** Evidence review (spotted while capturing the after-fix screenshot of BUG-003)   **Checks:** TC-UI-16
- **Steps:** As HR, calculate an end-of-service award, for example for Omar Hassan with reason 'force majeure'.
- **Expected:** The result names the reason and last working day, and the form keeps the chosen values so HR can change one input and recalculate.
- **Actual:** The result shows only the name, years, wage and award. The form is cleared back to its defaults.
- **Impact:** HR cannot tell which scenario a number belongs to, and printing or copying it loses that context. A mistake here is a wrong payout.
- **Evidence:** ![BUG-029 before](evidence/BUG-003-after.png)
- **Fix:** fix(eos): result names the reason and date, and the form keeps its values (BUG-029)
