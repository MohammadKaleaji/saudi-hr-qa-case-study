"""End-of-service API behaviour and the Iqama expiry report.

Fixed 'today' is 25 Nov 2026, so 'within 90 days' means an expiry on or before 23 Feb 2027.
Seed: Ahmed Khan (id 6, hired 1 Apr 2014, wage 14,650) expires 30 Dec 2026;
Omar Hassan expires 20 Jan 2027; Yousef Ibrahim expires 15 Mar 2028.
"""
import pytest

from helpers import new_employee, table_cells, unique_id


def eos(server, user, payload):
    return server.api(user).post(server.url("/api/eos"), json=payload)


def test_end_of_service_for_a_long_serving_resignation(server):
    """TC-EOS-21 | R1,R3,R5 | Ahmed (12.7 years, wage 14,650) resigning gets the full award of about 148,784"""
    r = eos(server, "hr", {"employee_id": 6, "end_date": "2026-11-25", "reason": "resignation"})
    assert r.status_code == 200
    assert r.json()["award"] == pytest.approx(148784, rel=0.01)


def test_end_of_service_result_shows_the_wage_used(server):
    """TC-EOS-22 | R3 | The result shows the wage used: basic + housing + transport"""
    body = eos(server, "hr", {"employee_id": 6, "end_date": "2026-11-25", "reason": "termination"}).json()
    assert body["monthly_wage"] == 14650


def test_end_of_service_needs_a_known_employee(server):
    """TC-EOS-23 | Brief | An unknown employee returns 404"""
    assert eos(server, "hr", {"employee_id": 99999, "end_date": "2026-11-25", "reason": "termination"}).status_code == 404


def test_end_of_service_rejects_a_bad_date(server):
    """TC-EOS-24 | Brief | A date that is not a real date returns 400"""
    assert eos(server, "hr", {"employee_id": 6, "end_date": "2026-02-31", "reason": "termination"}).status_code == 400


def test_end_of_service_is_not_open_to_managers(server):
    """TC-EOS-25 | Brief | A manager cannot use the calculator"""
    assert eos(server, "manager", {"employee_id": 6, "end_date": "2026-11-25", "reason": "termination"}).status_code == 403


# ---------------------------------------------------------------- Iqama report
def report_text(server):
    html = server.web("hr").get(server.url("/reports/iqama")).text
    return [" ".join(row) for row in table_cells(html, "iqama-row")]


def create_resident(server, name, expiry, saudi=False):
    data = new_employee(name_en=name, is_saudi=saudi, national_id=unique_id("1" if saudi else "2"), iqama_expiry=expiry)
    r = server.api("hr").post(server.url("/api/employees"), json=data)
    assert r.status_code == 201, r.text


def test_report_lists_iqamas_expiring_within_90_days(server):
    """TC-IQM-01 | Brief | The report lists Ahmed and Omar and leaves out Yousef"""
    rows = " | ".join(report_text(server))
    assert "Ahmed Khan" in rows and "Omar Hassan" in rows
    assert "Yousef Ibrahim" not in rows


def test_report_is_sorted_by_soonest_expiry(server):
    """TC-IQM-02 | Brief | The soonest expiry is listed first (Ahmed, then Omar)"""
    rows = report_text(server)
    names = [r for r in rows if "Ahmed Khan" in r or "Omar Hassan" in r]
    assert "Ahmed Khan" in names[0]


def test_day_90_is_included_and_day_91_is_excluded(server):
    """TC-IQM-03 | Brief | Expiry on day 90 (23 Feb 2027) is listed; day 91 (24 Feb 2027) is not"""
    create_resident(server, "Boundary Ninety", "2027-02-23")
    create_resident(server, "Boundary Ninetyone", "2027-02-24")
    rows = " | ".join(report_text(server))
    assert "Boundary Ninety " in rows + " " and "Boundary Ninetyone" not in rows


def test_already_expired_iqama_is_listed(server):
    """TC-IQM-04 | Brief | An Iqama that already expired is still listed"""
    create_resident(server, "Expired Already", "2026-10-01")
    assert "Expired Already" in " | ".join(report_text(server))


def test_saudi_citizens_never_appear(server):
    """TC-IQM-05 | Brief | A Saudi citizen is never in the Iqama report"""
    create_resident(server, "Citizen NoIqama", "2026-12-01", saudi=True)
    assert "Citizen NoIqama" not in " | ".join(report_text(server))
