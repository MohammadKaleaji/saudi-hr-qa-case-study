"""Business rules for SimpleHR KSA. Pure functions, no database access."""
from datetime import timedelta

# Python weekday(): Monday=0 ... Friday=4, Saturday=5, Sunday=6
WEEKEND_DAYS = (4, 5)  # Friday and Saturday (company policy, see product brief)
ANNUAL_LEAVE_ENTITLEMENT = 21  # days per calendar year (product brief)

EOS_REASONS = ("termination", "contract_end", "resignation")


def working_days(start, end):
    """Number of working days (Sunday to Thursday) from start to end, inclusive."""
    count = 0
    day = start
    while day <= end:
        if day.weekday() not in WEEKEND_DAYS:
            count += 1
        day += timedelta(days=1)
    return count


def years_of_service(hire_date, end_date):
    """Service in years as a decimal number."""
    return (end_date - hire_date).days / 365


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
        elif years < 5:
            award = award * (1 / 3)
        elif years < 10:
            award = award * (2 / 3)

    return round(award, 2)
