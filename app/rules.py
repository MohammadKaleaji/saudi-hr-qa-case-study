"""Business rules for SimpleHR KSA. Pure functions, no database access."""
from datetime import timedelta

# Python weekday(): Monday=0 ... Friday=4, Saturday=5, Sunday=6
WEEKEND_DAYS = (4, 5)  # Friday and Saturday (company policy, see product brief)
ANNUAL_LEAVE_ENTITLEMENT = 21  # days per calendar year (product brief)

EOS_REASONS = {
    "termination": "Termination by employer",
    "contract_end": "Contract ended",
    "resignation": "Resignation",
    # Rule R6: these two resignations are paid the full award.
    "resignation_force_majeure": "Resignation due to force majeure (full award)",
    "resignation_marriage_childbirth": (
        "Resignation by a woman within 6 months of marriage or 3 months of childbirth (full award)"
    ),
}


def working_days(start, end):
    """Number of working days (Sunday to Thursday) from start to end, inclusive."""
    count = 0
    day = start
    while day <= end:
        if day.weekday() not in WEEKEND_DAYS:
            count += 1
        day += timedelta(days=1)
    return count


def add_years(day, years):
    """The same calendar date `years` later. A 29 February hire date moves to 28 February."""
    try:
        return day.replace(year=day.year + years)
    except ValueError:
        return day.replace(year=day.year + years, day=28)


def completed_years(hire_date, on_date):
    """Whole years of service completed on `on_date` (an anniversary counts on the day itself)."""
    if on_date <= hire_date:
        return 0
    years = on_date.year - hire_date.year
    if add_years(hire_date, years) > on_date:
        years -= 1
    return years


def annual_leave_entitlement(hire_date, on_date):
    """21 days, rising to 30 days once 5 years of service are completed (rule R7)."""
    return 30 if completed_years(hire_date, on_date) >= 5 else ANNUAL_LEAVE_ENTITLEMENT


def years_of_service(hire_date, end_date):
    """Service in years: whole calendar years, plus the part of the last year as a fraction of that year.

    Counting by anniversaries (and not days / 365) means exactly 3 years is exactly 3.0,
    whatever leap days fall inside.
    """
    whole = completed_years(hire_date, end_date)
    if end_date <= hire_date:
        return 0.0
    start_of_part = add_years(hire_date, whole)
    next_anniversary = add_years(hire_date, whole + 1)
    fraction = (end_date - start_of_part).days / (next_anniversary - start_of_part).days
    return whole + fraction


def eos_award(years, monthly_wage, reason):
    """End-of-service award.

    Half a month's wage for each of the first five years and one month's wage
    for each year after that. On resignation the award is reduced.
    """
    first_five = min(years, 5) * 0.5 * monthly_wage
    after_five = max(years - 5, 0) * 1.0 * monthly_wage
    award = first_five + after_five

    if reason == "resignation":
        if years < 2:
            award = 0
        elif years <= 5:  # "not less than 2 years and up to 5 years": 5 years exactly is still one third
            award = award * (1 / 3)
        elif years < 10:
            award = award * (2 / 3)

    return round(award, 2)
