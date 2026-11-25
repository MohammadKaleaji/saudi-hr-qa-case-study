# 04 – Test cases and results

142 automated checks. 'Baseline' is the run against v1.0 (v1.0-baseline-1-g28cec54); 'After fixes' is the run against v1.1 (v1.0-qa-baseline-7-g7cfbedb). 'new' means the check was added during the fixes.
Reference column: R1-R10 are the Saudi rules in `01-research.md`; Q = open question in the test plan; EX = exploratory charter.

| ID | What is checked | Ref | Layer | Baseline | After fixes |
|---|---|---|---|---|---|
| TC-ACL-01 | The employee list needs a login | PDPL | API | Pass | Pass |
| TC-ACL-02 | An anonymous visit to /employees is sent to the login page | PDPL | API | Pass | Pass |
| TC-ACL-03 | An employee sees only their own record in the list | PDPL | API | Pass | Pass |
| TC-ACL-04 | An employee cannot open a colleague's record by ID | PDPL | API | Pass | Pass |
| TC-ACL-05 | An employee sees their own salary | Brief | API | Pass | Pass |
| TC-ACL-06 | A manager sees themself and their direct reports only | PDPL | API | Pass | Pass |
| TC-ACL-07 | A manager opening a direct report sees no salary fields | PDPL | API | Pass | Pass |
| TC-ACL-08 | A manager cannot open an employee outside their team (Ahmed Khan, id 6) | PDPL | API | Pass | Pass |
| TC-ACL-09 | HR sees every employee and their salary | Brief | API | Pass | Pass |
| TC-ACL-10 | The end-of-service page is HR and Admin only | Brief | API | Pass | Pass |
| TC-ACL-11 | The Iqama expiry report is HR and Admin only | Brief | API | Pass | Pass |
| TC-ACL-12 | An employee cannot open the edit page of another employee | PDPL | API | Pass | Pass |
| TC-ACL-13 | An employee cannot read a colleague's leave balance | PDPL | API | Pass | Pass |
| TC-ACL-14 | The end-of-service API is HR and Admin only | Brief | API | Pass | Pass |
| TC-ACL-15 | After logging out, the same cookie no longer opens the employee list | PDPL | API | Pass | Pass |
| TC-ACL-16 | An employee ID that does not exist returns 404 | Brief | API | Pass | Pass |
| TC-EMP-01 | HR can create a valid employee | Brief | API | Pass | Pass |
| TC-EMP-02 | An employee without an English name is rejected | Brief | API | Pass | Pass |
| TC-EMP-03 | An employee without an ID or Iqama number is rejected | Brief | API | Pass | Pass |
| TC-EMP-04 | An impossible hire date (30 Feb) is rejected | Brief | API | Pass | Pass |
| TC-EMP-05 | A salary that is not a number is rejected | Brief | API | Pass | Pass |
| TC-EMP-06 | An ID that is not exactly 10 digits is rejected (9-digits) | R10 | API | FAIL | Pass |
| TC-EMP-06 | An ID that is not exactly 10 digits is rejected (11-digits) | R10 | API | FAIL | Pass |
| TC-EMP-06 | An ID that is not exactly 10 digits is rejected (letters) | R10 | API | FAIL | Pass |
| TC-EMP-06 | An ID that is not exactly 10 digits is rejected (space-inside) | R10 | API | FAIL | Pass |
| TC-EMP-07 | A citizen cannot have an ID starting with 2 (that is a resident number) | R10 | API | FAIL | Pass |
| TC-EMP-08 | A resident cannot have an Iqama starting with 1 (that is a citizen number) | R10 | API | FAIL | Pass |
| TC-EMP-09 | An ID typed with Arabic-Indic digits is normalised to 0-9 or rejected, never stored as typed | R10 | API | FAIL | Pass |
| TC-EMP-10 | Two employees cannot share the same ID number | Brief | API | FAIL | Pass |
| TC-EMP-11 | A negative basic salary is rejected | Brief | API | FAIL | Pass |
| TC-EMP-12 | A line manager ID that does not exist is rejected | Brief | API | FAIL | Pass |
| TC-EMP-13 | A non-Saudi saved without an Iqama expiry would never reach the expiry report | Brief | API | FAIL | Pass |
| TC-EMP-14 | An employee login cannot create employees | Brief | API | Pass | Pass |
| TC-EMP-15 | HTML in a name is stored and returned as text, not interpreted | Security | API | Pass | Pass |
| TC-EOS-21 | Ahmed (12.7 years, wage 14,650) resigning gets the full award of about 148,784 | R1,R3,R5 | API | Pass | Pass |
| TC-EOS-22 | The result shows the wage used: basic + housing + transport | R3 | API | Pass | Pass |
| TC-EOS-23 | An unknown employee returns 404 | Brief | API | Pass | Pass |
| TC-EOS-24 | A date that is not a real date returns 400 | Brief | API | Pass | Pass |
| TC-EOS-25 | A manager cannot use the calculator | Brief | API | Pass | Pass |
| TC-IQM-01 | The report lists Ahmed and Omar and leaves out Yousef | Brief | API | Pass | Pass |
| TC-IQM-02 | The soonest expiry is listed first (Ahmed, then Omar) | Brief | API | Pass | Pass |
| TC-IQM-03 | Expiry on day 90 (23 Feb 2027) is listed; day 91 (24 Feb 2027) is not | Brief | API | Pass | Pass |
| TC-IQM-04 | An Iqama that already expired is still listed | Brief | API | Pass | Pass |
| TC-IQM-05 | A Saudi citizen is never in the Iqama report | Brief | API | Pass | Pass |
| TC-EXP-01 | A salary of NaN or Infinity is rejected (nan) | EX-4 | API | FAIL | Pass |
| TC-EXP-01 | A salary of NaN or Infinity is rejected (inf) | EX-4 | API | FAIL | Pass |
| TC-EXP-01 | A salary of NaN or Infinity is rejected (minus-inf) | EX-4 | API | FAIL | Pass |
| TC-EXP-02 | A 10,000-character name is rejected | EX-4 | API | FAIL | Pass |
| TC-EXP-03 | Leave in January 2023 is rejected for an employee hired in May 2023 (Mariam) | EX-4 | API | FAIL | Pass |
| TC-EXP-04 | Sending a JSON list where an object is expected returns 400, not 500 | EX-4 | API | FAIL | Pass |
| TC-EXP-05 | An absurdly large employee ID returns 404, not 500 | EX-4 | API | FAIL | Pass |
| TC-EXP-06 | A list as employee_id in the end-of-service API returns 4xx, not 500 | EX-4 | API | FAIL | Pass |
| TC-LVE-04 | An employee with under 5 years of service has 21 days | R7 | API | Pass | Pass |
| TC-LVE-05 | An employee who completed 5 years (hired 24 Nov 2021) has 30 days | R7 | API | FAIL | Pass |
| TC-LVE-06 | An employee one day short of 5 years (hired 26 Nov 2021) still has 21 days | R7 | API | Pass | Pass |
| TC-LVE-07 | A seeded employee with 6 years of service (Khalid, hired 2020) has 30 days | R7 | API | FAIL | Pass |
| TC-LVE-08 | A valid request is saved as pending with the right working-day count | Brief | API | Pass | Pass |
| TC-LVE-09 | An end date before the start date is rejected | Brief | API | Pass | Pass |
| TC-LVE-10 | A request with no dates is rejected | Brief | API | Pass | Pass |
| TC-LVE-11 | A request covering only Friday and Saturday (0 working days) is rejected | Brief | API | FAIL | Pass |
| TC-LVE-12 | A second request overlapping an existing one is rejected | EX-1 | API | FAIL | Pass |
| TC-LVE-13 | A request for far more days than the balance (60 working days) is rejected | Q2 | API | FAIL | Pass |
| TC-LVE-14 | Approving 3 working days reduces the remaining balance by 3 | Brief | API | Pass | Pass |
| TC-LVE-15 | A pending request does not change the balance | Brief | API | Pass | Pass |
| TC-LVE-16 | A rejected request does not change the balance | Brief | API | Pass | Pass |
| TC-LVE-17 | A manager can approve a direct report's request | Brief | API | Pass | Pass |
| TC-LVE-18 | A manager cannot approve a request from outside their team (HR manager's own leave) | Brief | API | Pass | Pass |
| TC-LVE-19 | An employee login cannot approve leave | Brief | API | Pass | Pass |
| TC-LVE-20 | HR cannot approve their own leave request | EX-3 | API | FAIL | Pass |
| TC-LVE-21 | An approved request cannot later be rejected | EX-1 | API | FAIL | Pass |
| TC-LVE-22 | A decision other than approved or rejected is refused | Brief | API | Pass | Pass |
| TC-LVE-23 | Deciding on a request that does not exist returns 404 | Brief | API | Pass | Pass |
| TC-LVE-24 | HR cannot self-approve, so the admin login can approve HR's leave | EX-3 | API | new | Pass |
| TC-LVE-25 | A manager cannot approve their own leave request | EX-3 | API | new | Pass |
| TC-LVE-26 | After a rejection the employee can ask for the same dates again | EX-1 | API | new | Pass |
| TC-LVE-27 | Two pending requests of 20 working days each cannot both be made against 30 days (Khalid) | Q2 | API | new | Pass |
| TC-SEC-07 | After many wrong passwords in a row, the login is blocked or slowed (HTTP 429) | OWASP | API | FAIL | Pass |
| TC-SEC-09 | While 'hr' is blocked, another user can still log in | BUG-022 | API | new | Pass |
| TC-SRC-01 | Searching 'omar' finds Omar Hassan | Brief | API | Pass | Pass |
| TC-SRC-02 | A partial name ('Shehri') finds Noura Al-Shehri | Brief | API | Pass | Pass |
| TC-SRC-03 | Searching the exact Arabic name 'عمر' finds Omar Hassan | Brief | API | Pass | Pass |
| TC-SRC-04 | A name that does not exist returns an empty list | Brief | API | Pass | Pass |
| TC-SRC-05 | '  omar  ' with spaces still finds Omar Hassan | Brief | API | Pass | Pass |
| TC-SRC-06 | Common Arabic spelling variants still find the person (alef-hamza) | R-AR | API | FAIL | Pass |
| TC-SRC-06 | Common Arabic spelling variants still find the person (ta-marbuta) | R-AR | API | FAIL | Pass |
| TC-SRC-06 | Common Arabic spelling variants still find the person (tashkeel) | R-AR | API | FAIL | Pass |
| TC-SEC-01 | The login error does not reveal whether the username exists | OWASP | API | Pass | Pass |
| TC-SEC-02 | The session cookie is HttpOnly and has a SameSite setting | OWASP | API | FAIL | Pass |
| TC-SEC-03 | A leave approval sent from another website (Origin header) is refused | OWASP | API | FAIL | Pass |
| TC-SEC-08 | The cross-site check does not block a normal approval made from the app itself | BUG-023 | API | new | Pass |
| TC-SEC-04 | Pages send X-Content-Type-Options and clickjacking protection | OWASP | API | FAIL | Pass |
| TC-SEC-05 | A broken URL returns a plain error without internal details | OWASP | API | Pass | Pass |
| TC-SEC-06 | A script typed into the search box is shown as text, not run | OWASP | API | Pass | Pass |
| TC-UI-01 | HR logs in and sees all 8 seeded employees | Brief | Browser | Pass | Pass |
| TC-UI-02 | A wrong password shows an error and keeps the user on the login page | Brief | Browser | Pass | Pass |
| TC-UI-03 | An employee does not see Approvals, End of service or Iqama expiry in the menu | Brief | Browser | Pass | Pass |
| TC-UI-04 | Employee requests 5 working days, the manager approves, the balance drops by 5 | Brief | Browser | Pass | Pass |
| TC-UI-05 | HR picks Ahmed, resignation on 25 Nov 2026, and sees an award of about 148,784 SAR | R1,R5 | Browser | Pass | Pass |
| TC-UI-06 | The reason list covers force majeure and a woman leaving after marriage or childbirth | R6 | Browser | FAIL | Pass |
| TC-UI-07 | An employee saved with an Arabic name shows the same Arabic text and is found by search | Brief | Browser | Pass | Pass |
| TC-UI-08 | Arabic names are shown with right-to-left direction | R-AR | Browser | FAIL | Pass |
| TC-UI-09 | A bad salary or date shows a plain message, not a Python error | Usability | Browser | FAIL | Pass |
| TC-UI-10 | After a validation error the other fields keep what the user typed | Usability | Browser | Pass | Pass |
| TC-UI-11 | At phone width (375 px) the employee list does not need sideways scrolling | Usability | Browser | FAIL | Pass |
| TC-UI-12 | Every visible field on the employee form has a label | Accessibility | Browser | Pass | Pass |
| TC-UI-13 | Log out returns to the login page | Brief | Browser | Pass | Pass |
| TC-UI-14 | Saving an existing employee again is not blocked by the duplicate-ID check | BUG-013 | Browser | new | Pass |
| TC-UI-16 | After calculating, the result states the reason and date and the form keeps the choices | BUG-029 | Browser | new | Pass |
| TC-UI-15 | HR opens the edit page and sees the employee's current values (page returned 500 in v1.0) | BUG-028 | Browser | new | Pass |
| TC-EOS-01 | Termination after exactly 3 years pays 1.5 months' wage | R1 | Unit | Pass | Pass |
| TC-EOS-02 | Exact anniversaries are paid as exact years, whatever leap days fall inside (2019-03-01-2022-03-01-15000.0) | R1,R2 | Unit | FAIL | Pass |
| TC-EOS-02 | Exact anniversaries are paid as exact years, whatever leap days fall inside (2018-07-15-2024-07-15-35000.0) | R1,R2 | Unit | FAIL | Pass |
| TC-EOS-02 | Exact anniversaries are paid as exact years, whatever leap days fall inside (2014-03-01-2024-03-01-75000.0) | R1,R2 | Unit | FAIL | Pass |
| TC-EOS-03 | Six months of service pays about half of one year's award | R2 | Unit | Pass | Pass |
| TC-EOS-04 | Three months of service pays about a quarter of one year's award | R2 | Unit | Pass | Pass |
| TC-EOS-05 | Housing and transport allowances count toward the wage (10,500 x 0.5 x 2 years) | R3 | Unit | Pass | Pass |
| TC-EOS-06 | 15 years: 5 x 5,000 + 10 x 10,000 = 125,000 | R1 | Unit | Pass | Pass |
| TC-EOS-07 | Contract end is paid like termination (no resignation reduction) | R1 | Unit | Pass | Pass |
| TC-EOS-08 | Last day equals hire day pays zero | R1 | Unit | Pass | Pass |
| TC-EOS-09 | Amounts are rounded to halalas (2 decimals) | R1 | Unit | Pass | Pass |
| TC-EOS-10 | A last day before the hire date is rejected | - | Unit | Pass | Pass |
| TC-EOS-11 | An unknown leaving reason is rejected | - | Unit | Pass | Pass |
| TC-EOS-12 | Resignation one day short of 2 years pays nothing | R4 | Unit | Pass | Pass |
| TC-EOS-13 | Resignation after 1 year 11 months pays nothing | R4 | Unit | Pass | Pass |
| TC-EOS-14 | Resignation at exactly 2 years pays one third (1/3 of 10,000) | R4 | Unit | Pass | Pass |
| TC-EOS-15 | Resignation at 3 years pays one third (1/3 of 15,000) | R4 | Unit | Pass | Pass |
| TC-EOS-16 | Resignation at 4 years 11 months pays one third | R4 | Unit | Pass | Pass |
| TC-EOS-17 | Resignation at exactly 5 years is still in the 2-to-5 band: one third of 25,000 | R4 | Unit | FAIL | Pass |
| TC-EOS-18 | Resignation at 5 years 1 month pays two thirds | R4 | Unit | Pass | Pass |
| TC-EOS-19 | Resignation at 9 years 11 months pays two thirds | R4 | Unit | Pass | Pass |
| TC-EOS-20 | Resignation at 10 years pays the full award (assumption R5) | R5 | Unit | Pass | Pass |
| TC-EOS-26 | Resignation because of force majeure at 1 year pays the full formula (5,000) | R6 | Unit | new | Pass |
| TC-EOS-27 | A woman resigning within 6 months of marriage or 3 months of childbirth at 3 years pays 15,000 | R6 | Unit | new | Pass |
| TC-EOS-28 | Every reason offered by the calculator is accepted | R1 | Unit | new | Pass |
| TC-EOS-29 | Hired 29 Feb 2020, leaving 28 Feb 2025 is exactly 5 years: resignation pays one third of 25,000 | R2 | Unit | new | Pass |
| TC-LVE-01 | Leave counts Sunday to Thursday and skips Friday and Saturday (start0-end0-5) | Brief | Unit | Pass | Pass |
| TC-LVE-01 | Leave counts Sunday to Thursday and skips Friday and Saturday (start1-end1-1) | Brief | Unit | Pass | Pass |
| TC-LVE-01 | Leave counts Sunday to Thursday and skips Friday and Saturday (start2-end2-10) | Brief | Unit | Pass | Pass |
| TC-LVE-01 | Leave counts Sunday to Thursday and skips Friday and Saturday (start3-end3-2) | Brief | Unit | Pass | Pass |
| TC-LVE-02 | A Friday or a Saturday on its own is zero working days (day0) | Brief | Unit | Pass | Pass |
| TC-LVE-02 | A Friday or a Saturday on its own is zero working days (day1) | Brief | Unit | Pass | Pass |
| TC-LVE-03 | 27 Dec 2026 (Sun) to 7 Jan 2027 (Thu) is 10 working days | Brief | Unit | Pass | Pass |
