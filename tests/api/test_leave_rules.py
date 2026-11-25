"""Annual leave: entitlement, requests, balance and approval workflow through the JSON API.

Calendar (2026): Sun 6 Dec, Thu 10 Dec, Fri 11 Dec, Sat 12 Dec, Sun 13 Dec. Fixed 'today' is 25 Nov 2026.
Seed logins: employee = Khalid (id 4, manager id 1), employee2 = Mariam (id 5, manager id 1),
manager = Abdullah (id 1), hr = Noura (id 2).
"""
import pytest

from helpers import new_employee


def request_leave(server, user, start, end):
    return server.api(user).post(server.url("/api/leave"), json={"start_date": start, "end_date": end})


def decide(server, user, leave_id, decision):
    return server.api(user).post(server.url(f"/api/leave/{leave_id}/decision"), json={"decision": decision})


def balance(server, employee_id):
    return server.api("hr").get(server.url(f"/api/leave/balance/{employee_id}")).json()


# ------------------------------------------------------------------ entitlement
def test_under_five_years_gets_21_days(server):
    """TC-LVE-04 | R7 | An employee with under 5 years of service has 21 days"""
    created = server.api("hr").post(server.url("/api/employees"), json=new_employee(hire_date="2023-05-01"))
    assert balance(server, created.json()["id"])["entitlement"] == 21


def test_five_years_of_service_gets_30_days(server):
    """TC-LVE-05 | R7 | An employee who completed 5 years (hired 24 Nov 2021) has 30 days"""
    created = server.api("hr").post(server.url("/api/employees"), json=new_employee(hire_date="2021-11-24"))
    assert balance(server, created.json()["id"])["entitlement"] == 30


def test_one_day_short_of_five_years_still_gets_21_days(server):
    """TC-LVE-06 | R7 | An employee one day short of 5 years (hired 26 Nov 2021) still has 21 days"""
    created = server.api("hr").post(server.url("/api/employees"), json=new_employee(hire_date="2021-11-26"))
    assert balance(server, created.json()["id"])["entitlement"] == 21


def test_long_serving_employee_gets_30_days(server):
    """TC-LVE-07 | R7 | A seeded employee with 6 years of service (Khalid, hired 2020) has 30 days"""
    assert balance(server, 4)["entitlement"] == 30


# ------------------------------------------------------------------ requests
def test_valid_request_is_created_as_pending(server):
    """TC-LVE-08 | Brief | A valid request is saved as pending with the right working-day count"""
    r = request_leave(server, "employee2", "2026-12-06", "2026-12-10")
    assert r.status_code == 201
    assert r.json()["status"] == "pending" and r.json()["days"] == 5


def test_end_before_start_is_rejected(server):
    """TC-LVE-09 | Brief | An end date before the start date is rejected"""
    assert request_leave(server, "employee2", "2027-02-10", "2027-02-01").status_code == 400


def test_missing_dates_are_rejected(server):
    """TC-LVE-10 | Brief | A request with no dates is rejected"""
    assert server.api("employee2").post(server.url("/api/leave"), json={}).status_code == 400


def test_weekend_only_request_is_rejected(server):
    """TC-LVE-11 | Brief | A request covering only Friday and Saturday (0 working days) is rejected"""
    assert request_leave(server, "employee2", "2027-03-05", "2027-03-06").status_code == 400


def test_overlapping_requests_are_rejected(server):
    """TC-LVE-12 | EX-1 | A second request overlapping an existing one is rejected"""
    assert request_leave(server, "employee2", "2027-04-04", "2027-04-08").status_code == 201
    assert request_leave(server, "employee2", "2027-04-06", "2027-04-10").status_code in (400, 409)


def test_request_above_the_remaining_balance_is_rejected(server):
    """TC-LVE-13 | Q2 | A request for far more days than the balance (60 working days) is rejected"""
    assert request_leave(server, "employee2", "2027-05-02", "2027-07-22").status_code in (400, 409)


# ---------------------------------------------------------------- balance
def test_approved_leave_reduces_the_balance(server):
    """TC-LVE-14 | Brief | Approving 3 working days reduces the remaining balance by 3"""
    before = balance(server, 5)["remaining"]
    leave_id = request_leave(server, "employee2", "2026-12-13", "2026-12-15").json()["id"]
    assert decide(server, "manager", leave_id, "approved").status_code == 200
    assert balance(server, 5)["remaining"] == before - 3


def test_pending_leave_does_not_reduce_the_balance(server):
    """TC-LVE-15 | Brief | A pending request does not change the balance"""
    before = balance(server, 5)["remaining"]
    assert request_leave(server, "employee2", "2026-12-27", "2026-12-28").status_code == 201
    assert balance(server, 5)["remaining"] == before


def test_rejected_leave_does_not_reduce_the_balance(server):
    """TC-LVE-16 | Brief | A rejected request does not change the balance"""
    before = balance(server, 5)["remaining"]
    leave_id = request_leave(server, "employee2", "2026-12-20", "2026-12-21").json()["id"]
    decide(server, "manager", leave_id, "rejected")
    assert balance(server, 5)["remaining"] == before


# ------------------------------------------------------------------ approval
def test_manager_can_approve_a_direct_report(server):
    """TC-LVE-17 | Brief | A manager can approve a direct report's request"""
    leave_id = request_leave(server, "employee", "2027-10-03", "2027-10-04").json()["id"]
    r = decide(server, "manager", leave_id, "approved")
    assert r.status_code == 200 and r.json()["status"] == "approved"


def test_manager_cannot_approve_someone_elses_team(server):
    """TC-LVE-18 | Brief | A manager cannot approve a request from outside their team (HR manager's own leave)"""
    leave_id = request_leave(server, "hr", "2027-11-07", "2027-11-08").json()["id"]
    assert decide(server, "manager", leave_id, "approved").status_code == 403


def test_employee_cannot_approve_leave(server):
    """TC-LVE-19 | Brief | An employee login cannot approve leave"""
    leave_id = request_leave(server, "employee2", "2027-12-05", "2027-12-06").json()["id"]
    assert decide(server, "employee", leave_id, "approved").status_code == 403


def test_hr_cannot_approve_their_own_leave(server):
    """TC-LVE-20 | EX-3 | HR cannot approve their own leave request"""
    leave_id = request_leave(server, "hr", "2028-01-09", "2028-01-10").json()["id"]
    assert decide(server, "hr", leave_id, "approved").status_code == 403


def test_a_decision_cannot_be_reversed(server):
    """TC-LVE-21 | EX-1 | An approved request cannot later be rejected"""
    leave_id = request_leave(server, "employee", "2028-02-06", "2028-02-07").json()["id"]
    assert decide(server, "manager", leave_id, "approved").status_code == 200
    assert decide(server, "manager", leave_id, "rejected").status_code in (400, 409)


def test_invalid_decision_value_is_rejected(server):
    """TC-LVE-22 | Brief | A decision other than approved or rejected is refused"""
    leave_id = request_leave(server, "employee", "2028-03-05", "2028-03-06").json()["id"]
    assert decide(server, "manager", leave_id, "maybe").status_code == 400


def test_decision_on_a_missing_request_is_not_found(server):
    """TC-LVE-23 | Brief | Deciding on a request that does not exist returns 404"""
    assert decide(server, "manager", 99999, "approved").status_code == 404


# ---- added with the fixes (BUG-004 to BUG-010): not part of the 129-test baseline ----
def test_admin_can_approve_an_hr_request(server):
    """TC-LVE-24 | EX-3 | HR cannot self-approve, so the admin login can approve HR's leave"""
    leave_id = request_leave(server, "hr", "2028-04-02", "2028-04-03").json()["id"]
    assert decide(server, "admin", leave_id, "approved").status_code == 200


def test_manager_cannot_approve_their_own_leave(server):
    """TC-LVE-25 | EX-3 | A manager cannot approve their own leave request"""
    leave_id = request_leave(server, "manager", "2028-05-07", "2028-05-08").json()["id"]
    assert decide(server, "manager", leave_id, "approved").status_code == 403


def test_a_rejected_request_does_not_block_the_same_dates(server):
    """TC-LVE-26 | EX-1 | After a rejection the employee can ask for the same dates again"""
    first = request_leave(server, "employee", "2028-06-04", "2028-06-05").json()["id"]
    decide(server, "manager", first, "rejected")
    assert request_leave(server, "employee", "2028-06-04", "2028-06-05").status_code == 201


def test_pending_requests_count_against_what_can_still_be_requested(server):
    """TC-LVE-27 | Q2 | Two pending requests of 20 working days each cannot both be made against 30 days (Khalid)"""
    assert request_leave(server, "employee", "2028-07-02", "2028-07-27").status_code == 201  # 20 working days
    assert request_leave(server, "employee", "2028-11-05", "2028-11-30").status_code in (400, 409)  # 20 more
