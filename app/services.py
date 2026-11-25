"""Application logic shared by the web pages and the JSON API."""
import os
from datetime import date, datetime, timedelta

from . import rules


def today():
    """Today's date. HR_FAKE_TODAY (YYYY-MM-DD) lets tests fix the clock."""
    fake = os.environ.get("HR_FAKE_TODAY")
    return date.fromisoformat(fake) if fake else date.today()


class Conflict(ValueError):
    """The request is valid but clashes with existing data or state (HTTP 409)."""


def parse_date(value, label="Date"):
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"{label} must be a valid date (YYYY-MM-DD)") from None


# ---------------------------------------------------------------- permissions
def can_view_employee(user, emp):
    if user["role"] in ("hr", "admin"):
        return True
    if emp["id"] == user["employee_id"]:
        return True
    return user["role"] == "manager" and emp["manager_id"] == user["employee_id"]


def can_view_salary(user, emp):
    return user["role"] in ("hr", "admin") or emp["id"] == user["employee_id"]


# ------------------------------------------------------------------ employees
def get_employee(db, employee_id):
    return db.execute("SELECT * FROM employees WHERE id = ?", (employee_id,)).fetchone()


def visible_employees(db, user, query=""):
    rows = db.execute("SELECT * FROM employees ORDER BY id").fetchall()
    rows = [r for r in rows if can_view_employee(user, r)]
    if query:
        q = query.strip().lower()
        rows = [r for r in rows if q in (r["name_en"] or "").lower() or q in (r["name_ar"] or "")]
    return rows


def employee_values(data):
    """Turn form or JSON input into column values. Raises ValueError on bad input."""

    def text(key):
        return str(data.get(key) or "").strip()

    def number(key):
        value = text(key)
        return float(value) if value else 0.0

    if not text("name_en"):
        raise ValueError("English name is required")
    if not text("national_id"):
        raise ValueError("ID or Iqama number is required")

    hire_date = parse_date(text("hire_date")).isoformat()
    iqama = text("iqama_expiry")
    iqama = parse_date(iqama).isoformat() if iqama else None
    manager = text("manager_id")

    return {
        "name_en": text("name_en"),
        "name_ar": text("name_ar"),
        "national_id": text("national_id"),
        "is_saudi": 1 if text("is_saudi") in ("1", "true", "True", "on") else 0,
        "hire_date": hire_date,
        "job_title": text("job_title"),
        "department": text("department"),
        "manager_id": int(manager) if manager else None,
        "basic_salary": number("basic_salary"),
        "housing_allowance": number("housing_allowance"),
        "transport_allowance": number("transport_allowance"),
        "iqama_expiry": iqama,
    }


def create_employee(db, data):
    values = employee_values(data)
    cols = ", ".join(values)
    marks = ", ".join("?" for _ in values)
    cur = db.execute(f"INSERT INTO employees ({cols}) VALUES ({marks})", tuple(values.values()))
    db.commit()
    return cur.lastrowid


def update_employee(db, employee_id, data):
    values = employee_values(data)
    sets = ", ".join(f"{k} = ?" for k in values)
    db.execute(f"UPDATE employees SET {sets} WHERE id = ?", (*values.values(), employee_id))
    db.commit()


# ---------------------------------------------------------------------- leave
def _leave_days(db, employee_id, year, status):
    return db.execute(
        "SELECT COALESCE(SUM(days), 0) FROM leave_requests"
        " WHERE employee_id = ? AND status = ? AND substr(start_date, 1, 4) = ?",
        (employee_id, status, str(year)),
    ).fetchone()[0]


def leave_balance(db, employee_id, year=None, on_date=None):
    """Annual leave for a year. Entitlement depends on service completed on `on_date` (rule R7).

    A request that crosses 31 December is charged to the year it starts in (open question Q3).
    """
    year = year or today().year
    if on_date is None:
        on_date = today() if year == today().year else date(year, 1, 1)
    emp = get_employee(db, employee_id)
    entitlement = rules.annual_leave_entitlement(parse_date(emp["hire_date"]), on_date)
    used = _leave_days(db, employee_id, year, "approved")
    pending = _leave_days(db, employee_id, year, "pending")
    return {
        "year": year,
        "entitlement": entitlement,
        "used": used,
        "pending": pending,
        "remaining": entitlement - used,
    }


def create_leave(db, employee_id, start, end):
    emp = get_employee(db, employee_id)
    start_d, end_d = parse_date(start, "Start date"), parse_date(end, "End date")
    if end_d < start_d:
        raise ValueError("End date must be on or after the start date")
    if start_d < parse_date(emp["hire_date"]):
        raise ValueError("Leave cannot start before the hire date")
    days = rules.working_days(start_d, end_d)
    if days == 0:
        raise ValueError("The request has no working days (Friday and Saturday are the weekend)")
    overlap = db.execute(
        "SELECT 1 FROM leave_requests WHERE employee_id = ? AND status IN ('pending', 'approved')"
        " AND start_date <= ? AND end_date >= ? LIMIT 1",
        (employee_id, end_d.isoformat(), start_d.isoformat()),
    ).fetchone()
    if overlap:
        raise Conflict("These dates overlap an existing leave request")
    balance = leave_balance(db, employee_id, year=start_d.year, on_date=start_d)
    available = balance["entitlement"] - balance["used"] - balance["pending"]
    if days > available:
        raise ValueError(f"The request is {days} working days but only {max(available, 0)} are available")
    cur = db.execute(
        "INSERT INTO leave_requests (employee_id, start_date, end_date, days, status, created_at)"
        " VALUES (?, ?, ?, ?, 'pending', ?)",
        (employee_id, start_d.isoformat(), end_d.isoformat(), days, today().isoformat()),
    )
    db.commit()
    return cur.lastrowid


def leave_for_employee(db, employee_id):
    return db.execute(
        "SELECT * FROM leave_requests WHERE employee_id = ? ORDER BY id DESC", (employee_id,)
    ).fetchall()


def decidable_leave(db, user):
    """Leave requests the user may approve or reject."""
    rows = db.execute(
        "SELECT l.*, e.name_en, e.manager_id FROM leave_requests l"
        " JOIN employees e ON e.id = l.employee_id ORDER BY l.id DESC"
    ).fetchall()
    if user["role"] in ("hr", "admin"):
        return rows
    return [r for r in rows if r["manager_id"] == user["employee_id"]]


def decide_leave(db, user, leave_id, decision):
    row = db.execute(
        "SELECT l.*, e.manager_id FROM leave_requests l JOIN employees e ON e.id = l.employee_id"
        " WHERE l.id = ?",
        (leave_id,),
    ).fetchone()
    if row is None:
        raise LookupError("Leave request not found")
    allowed = user["role"] in ("hr", "admin") or (
        user["role"] == "manager" and row["manager_id"] == user["employee_id"]
    )
    if not allowed:
        raise PermissionError("You cannot decide this request")
    if row["employee_id"] == user["employee_id"]:
        raise PermissionError("You cannot decide your own leave request")
    if row["status"] != "pending":
        raise Conflict(f"This request is already {row['status']}")
    db.execute(
        "UPDATE leave_requests SET status = ?, decided_by = ? WHERE id = ?",
        (decision, user["id"], leave_id),
    )
    db.commit()


# ---------------------------------------------------------------- end of service
def calculate_eos(emp, end_date, reason):
    if reason not in rules.EOS_REASONS:
        raise ValueError("Unknown reason")
    end = parse_date(end_date)
    hire = parse_date(emp["hire_date"])
    if end < hire:
        raise ValueError("End date is before the hire date")
    wage = emp["basic_salary"] + emp["housing_allowance"] + emp["transport_allowance"]
    years = rules.years_of_service(hire, end)
    return {
        "employee_id": emp["id"],
        "years_of_service": round(years, 4),
        "monthly_wage": wage,
        "reason": reason,
        "award": rules.eos_award(years, wage, reason),
        "currency": "SAR",
    }


# ------------------------------------------------------------------ iqama report
def iqama_expiring(db, within_days=90):
    limit = (today() + timedelta(days=within_days)).isoformat()
    return db.execute(
        "SELECT * FROM employees WHERE is_saudi = 0 AND iqama_expiry IS NOT NULL"
        " AND iqama_expiry <= ? ORDER BY iqama_expiry",
        (limit,),
    ).fetchall()
