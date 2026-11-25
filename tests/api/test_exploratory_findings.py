"""Checks that came out of exploratory session EX-4 (unusual values and malformed input).

The expected result is always the same: a clear 4xx answer, never a crash (500) and never bad data stored.
"""
import pytest
import requests

from helpers import new_employee


def post_employee(server, **overrides):
    return server.api("hr").post(server.url("/api/employees"), json=new_employee(**overrides))


@pytest.mark.parametrize("bad", ["nan", "inf", "-inf"], ids=["nan", "inf", "minus-inf"])
def test_salary_must_be_a_real_finite_number(server, bad):
    """TC-EXP-01 | EX-4 | A salary of NaN or Infinity is rejected"""
    assert post_employee(server, basic_salary=bad).status_code == 400


def test_name_has_a_sensible_length_limit(server):
    """TC-EXP-02 | EX-4 | A 10,000-character name is rejected"""
    assert post_employee(server, name_en="A" * 10000).status_code == 400


def test_leave_cannot_start_before_the_hire_date(server):
    """TC-EXP-03 | EX-4 | Leave in January 2023 is rejected for an employee hired in May 2023 (Mariam)"""
    r = server.api("employee2").post(
        server.url("/api/leave"), json={"start_date": "2023-01-01", "end_date": "2023-01-05"}
    )
    assert r.status_code == 400


def test_a_json_list_instead_of_an_object_is_a_client_error(server):
    """TC-EXP-04 | EX-4 | Sending a JSON list where an object is expected returns 400, not 500"""
    r = server.api("hr").post(server.url("/api/employees"), json=[1, 2, 3])
    assert 400 <= r.status_code < 500


def test_a_huge_employee_id_in_the_url_is_not_found(server):
    """TC-EXP-05 | EX-4 | An absurdly large employee ID returns 404, not 500"""
    r = server.api("hr").get(server.url("/api/employees/99999999999999999999"))
    assert r.status_code == 404


def test_employee_id_of_the_wrong_type_in_the_eos_api_is_a_client_error(server):
    """TC-EXP-06 | EX-4 | A list as employee_id in the end-of-service API returns 4xx, not 500"""
    r = server.api("hr").post(
        server.url("/api/eos"), json={"employee_id": [1], "end_date": "2026-11-25", "reason": "termination"}
    )
    assert 400 <= r.status_code < 500
