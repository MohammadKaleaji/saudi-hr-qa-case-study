"""Who can see and do what. Brief: employees see themselves; managers see direct reports (no salary);
HR and Admin see everyone; salary is visible to HR, Admin and the employee themself only.

Seed: employee login = Khalid (id 4), employee2 = Mariam (id 5), manager = Abdullah (id 1).
Abdullah's direct reports are ids 3, 4, 5 and 8.
"""
import pytest

from helpers import new_employee

SALARY_FIELDS = ("basic_salary", "housing_allowance", "transport_allowance")


def test_anonymous_api_call_is_rejected(server):
    """TC-ACL-01 | PDPL | The employee list needs a login"""
    assert server.api().get(server.url("/api/employees")).status_code == 401


def test_anonymous_web_page_redirects_to_login(server):
    """TC-ACL-02 | PDPL | An anonymous visit to /employees is sent to the login page"""
    r = server.web().get(server.url("/employees"), allow_redirects=False)
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_employee_list_contains_only_themselves(server):
    """TC-ACL-03 | PDPL | An employee sees only their own record in the list"""
    rows = server.api("employee").get(server.url("/api/employees")).json()
    assert [e["id"] for e in rows] == [4]


def test_employee_cannot_open_a_colleague_record(server):
    """TC-ACL-04 | PDPL | An employee cannot open a colleague's record by ID"""
    assert server.api("employee").get(server.url("/api/employees/5")).status_code == 403


def test_employee_can_see_their_own_salary(server):
    """TC-ACL-05 | Brief | An employee sees their own salary"""
    me = server.api("employee").get(server.url("/api/employees/4")).json()
    assert me["basic_salary"] == 12000


def test_manager_list_is_limited_to_the_team(server):
    """TC-ACL-06 | PDPL | A manager sees themself and their direct reports only"""
    ids = {e["id"] for e in server.api("manager").get(server.url("/api/employees")).json()}
    assert ids == {1, 3, 4, 5, 8}


def test_manager_sees_a_report_without_salary(server):
    """TC-ACL-07 | PDPL | A manager opening a direct report sees no salary fields"""
    report = server.api("manager").get(server.url("/api/employees/4")).json()
    assert not any(f in report for f in SALARY_FIELDS)


def test_manager_cannot_open_someone_outside_the_team(server):
    """TC-ACL-08 | PDPL | A manager cannot open an employee outside their team (Ahmed Khan, id 6)"""
    assert server.api("manager").get(server.url("/api/employees/6")).status_code == 403


def test_hr_sees_all_employees_with_salary(server):
    """TC-ACL-09 | Brief | HR sees every employee and their salary"""
    rows = server.api("hr").get(server.url("/api/employees")).json()
    assert len(rows) >= 8 and all("basic_salary" in e for e in rows)


def test_employee_cannot_open_the_end_of_service_page(server):
    """TC-ACL-10 | Brief | The end-of-service page is HR and Admin only"""
    assert server.web("employee").get(server.url("/eos")).status_code == 403


def test_employee_cannot_open_the_iqama_report(server):
    """TC-ACL-11 | Brief | The Iqama expiry report is HR and Admin only"""
    assert server.web("employee").get(server.url("/reports/iqama")).status_code == 403


def test_employee_cannot_open_a_colleague_edit_page(server):
    """TC-ACL-12 | PDPL | An employee cannot open the edit page of another employee"""
    assert server.web("employee").get(server.url("/employees/5/edit")).status_code == 403


def test_employee_cannot_read_a_colleague_leave_balance(server):
    """TC-ACL-13 | PDPL | An employee cannot read a colleague's leave balance"""
    assert server.api("employee").get(server.url("/api/leave/balance/5")).status_code == 403


def test_employee_cannot_use_the_end_of_service_api(server):
    """TC-ACL-14 | Brief | The end-of-service API is HR and Admin only"""
    r = server.api("employee").post(server.url("/api/eos"), json={"employee_id": 6, "end_date": "2026-11-25", "reason": "termination"})
    assert r.status_code == 403


def test_session_ends_at_logout(server):
    """TC-ACL-15 | PDPL | After logging out, the same cookie no longer opens the employee list"""
    s = server.web("hr")
    assert s.get(server.url("/employees"), allow_redirects=False).status_code == 200
    s.get(server.url("/logout"))
    assert s.get(server.url("/employees"), allow_redirects=False).status_code == 302


def test_unknown_employee_is_404(server):
    """TC-ACL-16 | Brief | An employee ID that does not exist returns 404"""
    assert server.api("hr").get(server.url("/api/employees/99999")).status_code == 404
