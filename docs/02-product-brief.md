# 02 – Product brief: SimpleHR KSA (demo)

This is the short brief the first version (v1.0) was built from. It is intentionally brief, the way many real briefs are. QA's job in this case study is to check the system against the Saudi rules in `01-research.md`, not only against this brief.

## Goal

A small HR system for a Saudi company of about 50 people, running on localhost for demonstration.

## Users and roles

| Role | Can do |
|---|---|
| Employee | See own record and own leave. Request annual leave. |
| Manager | Everything an employee can, plus see direct reports and approve or reject their leave. |
| HR | See and edit all employees. Run the end-of-service calculator. See the Iqama expiry report. |
| Admin | Same as HR. |

Salary details are visible to HR, Admin, and the employee themself only.

## Features

1. **Employee records.** HR adds and edits employees: name in English and Arabic, national ID or Iqama number (10 digits), nationality (Saudi or non-Saudi), hire date, job title, department, line manager, monthly salary (basic, housing, transport), and Iqama expiry for non-Saudis.
2. **Search.** Find employees by name in English or Arabic.
3. **Annual leave.** An employee requests leave with a start and end date. Leave days are counted as working days (Sunday to Thursday; Friday and Saturday are the weekend). Entitlement is 21 days per calendar year. The balance is shown. The line manager approves or rejects.
4. **End-of-service calculator.** For a leaving employee, HR enters the end date and the reason (employer termination, contract end, or resignation). The award is half a month's salary per year for the first five years and one month per year after. Resignation reduces the award as the Labor Law says.
5. **Iqama expiry report.** Non-Saudi employees whose Iqama expires within 90 days.

## Out of scope

Payroll, GOSI, attendance, Hijri calendar, notifications, document uploads.

## Non-functional

- Runs locally with one command.
- Arabic text must be entered, stored, displayed and searched correctly.
- Demo data is fictional. The demo logins are for localhost only.

## Product decision recorded by QA (open question)

The Labor Law page read for this project does not say whether annual-leave days are calendar days or working days. This brief picks **working days (Sunday–Thursday)**. The product owner should confirm this with HR or legal advice.
