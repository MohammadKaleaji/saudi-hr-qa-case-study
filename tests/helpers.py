"""Small helpers shared by the test files."""
import itertools
import re

_counter = itertools.count(1)


def unique_id(prefix="1"):
    """A fresh 10-digit ID starting with the given digit (1 = citizen, 2 = resident)."""
    return f"{prefix}{8800000 + next(_counter):09d}"[:10]


def new_employee(**overrides):
    data = {
        "name_en": "Test Person",
        "name_ar": "شخص تجريبي",
        "national_id": unique_id("1"),
        "is_saudi": True,
        "hire_date": "2024-01-15",
        "job_title": "Tester",
        "department": "QA",
        "manager_id": 1,
        "basic_salary": 9000,
        "housing_allowance": 2000,
        "transport_allowance": 500,
    }
    data.update(overrides)
    return data


def table_cells(html, testid):
    """Text of the first cell in each row marked data-testid=<testid> (simple HTML scrape)."""
    rows = re.findall(rf'<tr data-testid="{testid}">(.*?)</tr>', html, flags=re.S)
    return [re.sub(r"<[^>]+>", " ", row).split() for row in rows]
