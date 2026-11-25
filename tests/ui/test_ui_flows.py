"""Browser tests (Microsoft Edge via Playwright): real user flows, Arabic display and small screens."""
import re

import pytest

from conftest import ui_login


def logout(page):
    page.click("text=Log out")
    page.wait_for_url(re.compile(r"/login"))


def test_hr_login_shows_the_employee_list(page):
    """TC-UI-01 | Brief | HR logs in and sees all 8 seeded employees"""
    ui_login(page, "hr")
    assert page.locator('[data-testid="employee-row"]').count() == 8


def test_wrong_password_shows_an_error_and_stays_on_login(page):
    """TC-UI-02 | Brief | A wrong password shows an error and keeps the user on the login page"""
    page.goto(page.server.url("/login"))
    page.fill("#username", "hr")
    page.fill("#password", "not-the-password")
    page.click("#login-button")
    assert "Invalid" in page.locator('[data-testid="flash"]').inner_text()
    assert "/login" in page.url


def test_employee_menu_hides_hr_and_manager_links(page):
    """TC-UI-03 | Brief | An employee does not see Approvals, End of service or Iqama expiry in the menu"""
    ui_login(page, "employee")
    nav = page.locator("nav").inner_text()
    assert "Approvals" not in nav and "End of service" not in nav and "Iqama" not in nav


def test_leave_request_and_approval_end_to_end(page):
    """TC-UI-04 | Brief | Employee requests 5 working days, the manager approves, the balance drops by 5"""
    ui_login(page, "employee2")
    page.goto(page.server.url("/leave"))
    before = int(page.locator('[data-testid="remaining"]').inner_text())
    page.goto(page.server.url("/leave/new"))
    page.fill("#start_date", "2026-12-06")
    page.fill("#end_date", "2026-12-10")
    page.click("#submit-leave")
    row = page.locator('[data-testid="leave-row"]').first
    assert "pending" in row.inner_text() and "5" in row.inner_text()
    logout(page)

    ui_login(page, "manager")
    page.goto(page.server.url("/leave/approvals"))
    page.locator('[data-testid="approval-row"]', has_text="Mariam").first.locator("button.approve").click()
    assert "approved" in page.locator('[data-testid="approval-row"]', has_text="Mariam").first.inner_text()
    logout(page)

    ui_login(page, "employee2")
    page.goto(page.server.url("/leave"))
    assert int(page.locator('[data-testid="remaining"]').inner_text()) == before - 5


def test_hr_calculates_end_of_service_in_the_browser(page):
    """TC-UI-05 | R1,R5 | HR picks Ahmed, resignation on 25 Nov 2026, and sees an award of about 148,784 SAR"""
    ui_login(page, "hr")
    page.goto(page.server.url("/eos"))
    page.select_option("#employee_id", label="Ahmed Khan")
    page.fill("#end_date", "2026-11-25")
    page.select_option("#reason", value="resignation")
    page.click("#calculate")
    award = float(page.locator('[data-testid="eos-award"]').inner_text().replace(",", ""))
    assert award == pytest.approx(148784, rel=0.01)


def test_calculator_offers_the_full_award_exceptions(page):
    """TC-UI-06 | R6 | The reason list covers force majeure and a woman leaving after marriage or childbirth"""
    ui_login(page, "hr")
    page.goto(page.server.url("/eos"))
    options = " | ".join(page.locator("#reason option").all_inner_texts()).lower()
    assert "force majeure" in options
    assert "marriage" in options and "childbirth" in options


def test_arabic_name_can_be_saved_displayed_and_searched(page):
    """TC-UI-07 | Brief | An employee saved with an Arabic name shows the same Arabic text and is found by search"""
    arabic = "سلطان الزهراني"
    ui_login(page, "hr")
    page.goto(page.server.url("/employees/new"))
    page.fill("#name_en", "Sultan Al-Zahrani")
    page.fill("#name_ar", arabic)
    page.fill("#national_id", "1011223344")
    page.fill("#hire_date", "2025-02-01")
    page.fill("#basic_salary", "9000")
    page.click("#save-employee")
    assert page.locator('[data-testid="employee-name-ar"]').inner_text() == arabic
    page.goto(page.server.url("/employees"))
    page.fill("#search", "الزهراني")
    page.click("#search-button")
    assert page.locator('[data-testid="employee-row"]').count() == 1


def test_arabic_text_is_displayed_right_to_left(page):
    """TC-UI-08 | R-AR | Arabic names are shown with right-to-left direction"""
    ui_login(page, "hr")
    page.goto(page.server.url("/employees/3"))
    direction = page.locator('[data-testid="employee-name-ar"]').evaluate("el => getComputedStyle(el).direction")
    assert direction == "rtl"


def test_validation_messages_are_readable_by_a_person(page):
    """TC-UI-09 | Usability | A bad salary or date shows a plain message, not a Python error"""
    ui_login(page, "hr")
    page.goto(page.server.url("/employees/new"))
    page.fill("#name_en", "Message Check")
    page.fill("#national_id", "1055667788")
    page.fill("#hire_date", "2025-02-01")
    page.fill("#basic_salary", "abc")
    page.click("#save-employee")
    message = page.locator('[data-testid="flash"]').inner_text().lower()
    assert "could not convert" not in message and "does not match format" not in message


def test_form_keeps_typed_values_after_an_error(page):
    """TC-UI-10 | Usability | After a validation error the other fields keep what the user typed"""
    ui_login(page, "hr")
    page.goto(page.server.url("/employees/new"))
    page.fill("#job_title", "Data Analyst")
    page.click("#save-employee")
    assert page.locator('[data-testid="flash"]').count() == 1
    assert page.input_value("#job_title") == "Data Analyst"


def test_employee_list_fits_a_phone_screen(page):
    """TC-UI-11 | Usability | At phone width (375 px) the employee list does not need sideways scrolling"""
    page.set_viewport_size({"width": 375, "height": 700})
    ui_login(page, "hr")
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    assert overflow <= 1


def test_form_fields_have_labels(page):
    """TC-UI-12 | Accessibility | Every visible field on the employee form has a label"""
    ui_login(page, "hr")
    page.goto(page.server.url("/employees/new"))
    unlabeled = page.evaluate(
        "Array.from(document.querySelectorAll('#employee-form input, #employee-form select'))"
        ".filter(el => el.type !== 'hidden' && el.labels.length === 0).length"
    )
    assert unlabeled == 0


def test_log_out_returns_to_the_login_page(page):
    """TC-UI-13 | Brief | Log out returns to the login page"""
    ui_login(page, "hr")
    logout(page)
    assert page.locator("#login-button").is_visible()


# ---- added with the fixes: not part of the 129-test baseline ----
def test_hr_can_edit_an_existing_employee_without_a_duplicate_id_error(page):
    """TC-UI-14 | BUG-013 | Saving an existing employee again is not blocked by the duplicate-ID check"""
    ui_login(page, "hr")
    page.goto(page.server.url("/employees/3/edit"))
    page.fill("#job_title", "Senior QA Engineer")
    page.click("#save-employee")
    assert page.locator('[data-testid="flash"]').inner_text().startswith("Employee saved")
    assert "Senior QA Engineer" in page.content()


def test_calculator_result_names_the_reason_and_keeps_the_form(page):
    """TC-UI-16 | BUG-029 | After calculating, the result states the reason and date and the form keeps the choices"""
    ui_login(page, "hr")
    page.goto(page.server.url("/eos"))
    page.select_option("#employee_id", label="Omar Hassan")
    page.fill("#end_date", "2023-06-01")
    page.select_option("#reason", value="resignation_force_majeure")
    page.click("#calculate")
    result = page.locator('[data-testid="eos-result"]').inner_text().lower()
    assert "force majeure" in result and "2023-06-01" in result
    assert page.input_value("#employee_id") == "3"
    assert page.input_value("#end_date") == "2023-06-01"
    assert page.input_value("#reason") == "resignation_force_majeure"


def test_edit_page_opens_with_the_current_values(page):
    """TC-UI-15 | BUG-028 | HR opens the edit page and sees the employee's current values (page returned 500 in v1.0)"""
    ui_login(page, "hr")
    response = page.goto(page.server.url("/employees/3/edit"))
    assert response.status == 200
    assert page.input_value("#name_en") == "Omar Hassan"
    assert page.input_value("#name_ar") == "عمر حسن"
