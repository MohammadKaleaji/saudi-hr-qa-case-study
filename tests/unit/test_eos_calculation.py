"""End-of-service award. Expected values are worked out by hand from rules R1-R6 in docs/01-research.md.

Wage used in most cases is SAR 10,000 a month, so the formula is easy to check:
  first five years: 0.5 x 10,000 = 5,000 per year;  after five years: 10,000 per year.
"""
import pytest

from app import services


def award(hire, end, reason="termination", basic=10000.0, housing=0.0, transport=0.0):
    employee = {"id": 1, "hire_date": hire, "basic_salary": basic,
                "housing_allowance": housing, "transport_allowance": transport}
    return services.calculate_eos(employee, end, reason)["award"]


# --------------------------------------------------------------- full formula
def test_three_whole_years_without_leap_day():
    """TC-EOS-01 | R1 | Termination after exactly 3 years pays 1.5 months' wage"""
    assert award("2021-01-01", "2024-01-01") == pytest.approx(15000.00, abs=0.01)


@pytest.mark.parametrize(
    "hire,end,expected",
    [
        ("2019-03-01", "2022-03-01", 15000.00),   # 3 years, spans 29 Feb 2020
        ("2018-07-15", "2024-07-15", 35000.00),   # 6 years: 25,000 + 10,000
        ("2014-03-01", "2024-03-01", 75000.00),   # 10 years: 25,000 + 50,000
    ],
)
def test_whole_years_are_paid_as_whole_years_even_with_leap_days(hire, end, expected):
    """TC-EOS-02 | R1,R2 | Exact anniversaries are paid as exact years, whatever leap days fall inside"""
    assert award(hire, end) == pytest.approx(expected, abs=0.01)


def test_six_months_is_paid_in_proportion():
    """TC-EOS-03 | R2 | Six months of service pays about half of one year's award"""
    assert award("2023-01-01", "2023-07-01") == pytest.approx(2500.00, rel=0.01)


def test_three_months_in_first_year_is_paid_in_proportion():
    """TC-EOS-04 | R2 | Three months of service pays about a quarter of one year's award"""
    assert award("2025-09-01", "2025-12-01") == pytest.approx(1250.00, rel=0.02)


def test_wage_includes_allowances():
    """TC-EOS-05 | R3 | Housing and transport allowances count toward the wage (10,500 x 0.5 x 2 years)"""
    assert award("2021-01-01", "2023-01-01", basic=8000, housing=2000, transport=500) == pytest.approx(10500.00, abs=0.01)


def test_fifteen_years_termination():
    """TC-EOS-06 | R1 | 15 years: 5 x 5,000 + 10 x 10,000 = 125,000"""
    assert award("2010-01-01", "2025-01-01") == pytest.approx(125000.00, rel=0.005)


def test_contract_end_pays_the_full_formula():
    """TC-EOS-07 | R1 | Contract end is paid like termination (no resignation reduction)"""
    assert award("2021-01-01", "2024-01-01", reason="contract_end") == pytest.approx(15000.00, abs=0.01)


def test_zero_service_pays_nothing():
    """TC-EOS-08 | R1 | Last day equals hire day pays zero"""
    assert award("2025-01-01", "2025-01-01") == 0


def test_award_has_at_most_two_decimals():
    """TC-EOS-09 | R1 | Amounts are rounded to halalas (2 decimals)"""
    value = award("2021-01-01", "2024-01-01", basic=9876.54)
    assert value == round(value, 2)


# ----------------------------------------------------------- invalid input
def test_end_date_before_hire_date_is_rejected():
    """TC-EOS-10 | - | A last day before the hire date is rejected"""
    with pytest.raises(ValueError):
        award("2025-01-01", "2024-12-31")


def test_unknown_reason_is_rejected():
    """TC-EOS-11 | - | An unknown leaving reason is rejected"""
    with pytest.raises(ValueError):
        award("2021-01-01", "2024-01-01", reason="retired")


# ------------------------------------------------------------------ resignation
def test_resignation_one_day_before_two_years_pays_nothing():
    """TC-EOS-12 | R4 | Resignation one day short of 2 years pays nothing"""
    assert award("2021-01-01", "2022-12-31", reason="resignation") == 0


def test_resignation_after_one_year_eleven_months_pays_nothing():
    """TC-EOS-13 | R4 | Resignation after 1 year 11 months pays nothing"""
    assert award("2022-01-01", "2023-11-30", reason="resignation") == 0


def test_resignation_at_exactly_two_years_pays_one_third():
    """TC-EOS-14 | R4 | Resignation at exactly 2 years pays one third (1/3 of 10,000)"""
    assert award("2021-01-01", "2023-01-01", reason="resignation") == pytest.approx(3333.33, abs=0.01)


def test_resignation_at_three_years_pays_one_third():
    """TC-EOS-15 | R4 | Resignation at 3 years pays one third (1/3 of 15,000)"""
    assert award("2021-01-01", "2024-01-01", reason="resignation") == pytest.approx(5000.00, abs=0.01)


def test_resignation_at_four_years_eleven_months_pays_one_third():
    """TC-EOS-16 | R4 | Resignation at 4 years 11 months pays one third"""
    assert award("2021-01-01", "2025-12-01", reason="resignation") == pytest.approx(8194.44, rel=0.01)


def test_resignation_at_exactly_five_years_pays_one_third():
    """TC-EOS-17 | R4 | Resignation at exactly 5 years is still in the 2-to-5 band: one third of 25,000"""
    assert award("2021-01-01", "2026-01-01", reason="resignation") == pytest.approx(8333.33, abs=0.01)


def test_resignation_just_after_five_years_pays_two_thirds():
    """TC-EOS-18 | R4 | Resignation at 5 years 1 month pays two thirds"""
    assert award("2021-01-01", "2026-02-01", reason="resignation") == pytest.approx(17222.22, rel=0.01)


def test_resignation_at_nine_years_eleven_months_pays_two_thirds():
    """TC-EOS-19 | R4 | Resignation at 9 years 11 months pays two thirds"""
    assert award("2016-01-01", "2025-12-01", reason="resignation") == pytest.approx(49444.44, rel=0.01)


def test_resignation_at_ten_years_pays_the_full_award():
    """TC-EOS-20 | R5 | Resignation at 10 years pays the full award (assumption R5)"""
    assert award("2016-01-01", "2026-01-01", reason="resignation") == pytest.approx(75000.00, rel=0.01)


# ---- added with the fixes (BUG-001 to BUG-003): not part of the 129-test baseline ----
def test_force_majeure_resignation_pays_full_award_even_under_two_years():
    """TC-EOS-26 | R6 | Resignation because of force majeure at 1 year pays the full formula (5,000)"""
    assert award("2021-01-01", "2022-01-01", reason="resignation_force_majeure") == pytest.approx(5000.00, abs=0.01)


def test_marriage_or_childbirth_resignation_pays_full_award():
    """TC-EOS-27 | R6 | A woman resigning within 6 months of marriage or 3 months of childbirth at 3 years pays 15,000"""
    assert award("2021-01-01", "2024-01-01", reason="resignation_marriage_childbirth") == pytest.approx(15000.00, abs=0.01)


def test_every_listed_reason_can_be_calculated():
    """TC-EOS-28 | R1 | Every reason offered by the calculator is accepted"""
    from app import rules

    for reason in rules.EOS_REASONS:
        assert award("2021-01-01", "2024-01-01", reason=reason) >= 0


def test_hire_on_29_february_counts_28_february_as_the_anniversary():
    """TC-EOS-29 | R2 | Hired 29 Feb 2020, leaving 28 Feb 2025 is exactly 5 years: resignation pays one third of 25,000"""
    assert award("2020-02-29", "2025-02-28", reason="resignation") == pytest.approx(8333.33, abs=0.01)
