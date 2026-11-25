"""Employee records: creating, validating and finding employees through the JSON API."""
import pytest

from helpers import new_employee, unique_id


def create(server, **overrides):
    return server.api("hr").post(server.url("/api/employees"), json=new_employee(**overrides))


def test_hr_can_create_a_valid_employee(server):
    """TC-EMP-01 | Brief | HR can create a valid employee"""
    r = create(server)
    assert r.status_code == 201, r.text
    assert "id" in r.json()


def test_english_name_is_required(server):
    """TC-EMP-02 | Brief | An employee without an English name is rejected"""
    assert create(server, name_en="").status_code == 400


def test_id_number_is_required(server):
    """TC-EMP-03 | Brief | An employee without an ID or Iqama number is rejected"""
    assert create(server, national_id="").status_code == 400


def test_hire_date_must_be_a_real_date(server):
    """TC-EMP-04 | Brief | An impossible hire date (30 Feb) is rejected"""
    assert create(server, hire_date="2024-02-30").status_code == 400


def test_salary_must_be_a_number(server):
    """TC-EMP-05 | Brief | A salary that is not a number is rejected"""
    assert create(server, basic_salary="abc").status_code == 400


@pytest.mark.parametrize(
    "bad_id",
    ["123456789", "12345678901", "10123ABCDE", "1012 345678"],
    ids=["9-digits", "11-digits", "letters", "space-inside"],
)
def test_id_number_must_be_ten_digits(server, bad_id):
    """TC-EMP-06 | R10 | An ID that is not exactly 10 digits is rejected"""
    assert create(server, national_id=bad_id).status_code == 400


def test_saudi_citizen_id_must_start_with_1(server):
    """TC-EMP-07 | R10 | A citizen cannot have an ID starting with 2 (that is a resident number)"""
    assert create(server, is_saudi=True, national_id=unique_id("2")).status_code == 400


def test_non_saudi_iqama_must_start_with_2(server):
    """TC-EMP-08 | R10 | A resident cannot have an Iqama starting with 1 (that is a citizen number)"""
    r = create(server, is_saudi=False, national_id=unique_id("1"), iqama_expiry="2027-06-01")
    assert r.status_code == 400


def test_arabic_indic_digits_in_id_are_not_stored_as_typed(server):
    """TC-EMP-09 | R10 | An ID typed with Arabic-Indic digits is normalised to 0-9 or rejected, never stored as typed"""
    r = create(server, national_id="١٠١٢٣٤٥٦٧٩١")
    if r.status_code == 201:
        stored = server.api("hr").get(server.url(f"/api/employees/{r.json()['id']}")).json()
        assert stored["national_id"].isascii()
    else:
        assert r.status_code == 400


def test_duplicate_id_number_is_rejected(server):
    """TC-EMP-10 | Brief | Two employees cannot share the same ID number"""
    shared = unique_id("1")
    assert create(server, national_id=shared).status_code == 201
    assert create(server, national_id=shared).status_code in (400, 409)


def test_negative_salary_is_rejected(server):
    """TC-EMP-11 | Brief | A negative basic salary is rejected"""
    assert create(server, basic_salary=-5000).status_code == 400


def test_unknown_line_manager_is_rejected(server):
    """TC-EMP-12 | Brief | A line manager ID that does not exist is rejected"""
    assert create(server, manager_id=9999).status_code == 400


def test_non_saudi_needs_an_iqama_expiry_date(server):
    """TC-EMP-13 | Brief | A non-Saudi saved without an Iqama expiry would never reach the expiry report"""
    r = create(server, is_saudi=False, national_id=unique_id("2"), iqama_expiry="")
    assert r.status_code == 400


def test_employee_role_cannot_create_employees(server):
    """TC-EMP-14 | Brief | An employee login cannot create employees"""
    r = server.api("employee").post(server.url("/api/employees"), json=new_employee())
    assert r.status_code == 403


def test_script_in_a_name_is_returned_as_plain_text(server):
    """TC-EMP-15 | Security | HTML in a name is stored and returned as text, not interpreted"""
    payload = "<img src=x onerror=alert(1)>"
    created = create(server, name_en=payload)
    assert created.status_code == 201
    page = server.web("hr").get(server.url(f"/employees/{created.json()['id']}")).text
    assert payload not in page
    assert "&lt;img" in page
