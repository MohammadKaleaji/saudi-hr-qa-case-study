"""JSON API used by the API tests. Same rules as the web pages."""
from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash

from . import services, throttle
from .auth import current_user, login_required, roles_required
from .db import get_db

bp = Blueprint("api", __name__, url_prefix="/api")

SALARY_FIELDS = ("basic_salary", "housing_allowance", "transport_allowance")


def json_body():
    """The request body if it is a JSON object, otherwise None."""
    body = request.get_json(silent=True)
    return body if isinstance(body, dict) else None


def bad_body():
    return jsonify(error="Send a JSON object"), 400


def as_int(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().isdigit():
        return int(value)
    return None


def employee_dict(emp, show_salary):
    data = dict(emp)
    if not show_salary:
        for field in SALARY_FIELDS:
            data.pop(field, None)
    return data


@bp.route("/login", methods=["POST"])
def login():
    body = json_body()
    if body is None:
        return bad_body()
    ip, username = request.remote_addr, str(body.get("username", ""))
    wait = throttle.retry_after(ip, username)
    if wait:
        return jsonify(error="Too many failed attempts. Try again later."), 429, {"Retry-After": str(wait)}
    row = get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if row and check_password_hash(row["password_hash"], str(body.get("password", ""))):
        throttle.clear(ip, username)
        session.clear()
        session["user_id"] = row["id"]
        return jsonify(username=row["username"], role=row["role"])
    throttle.record_failure(ip, username)
    return jsonify(error="Invalid username or password"), 401


@bp.route("/employees")
@login_required
def employees():
    user = current_user()
    rows = services.visible_employees(get_db(), user, request.args.get("q", ""))
    return jsonify([employee_dict(r, services.can_view_salary(user, r)) for r in rows])


@bp.route("/employees/<int:employee_id>")
@login_required
def employee(employee_id):
    user = current_user()
    emp = services.get_employee(get_db(), employee_id)
    if emp is None:
        return jsonify(error="Not found"), 404
    if not services.can_view_employee(user, emp):
        return jsonify(error="Forbidden"), 403
    return jsonify(employee_dict(emp, services.can_view_salary(user, emp)))


@bp.route("/employees", methods=["POST"])
@roles_required("hr", "admin")
def employee_create():
    body = json_body()
    if body is None:
        return bad_body()
    try:
        new_id = services.create_employee(get_db(), body)
    except services.Conflict as exc:
        return jsonify(error=str(exc)), 409
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    return jsonify(id=new_id), 201


@bp.route("/leave/balance/<int:employee_id>")
@login_required
def leave_balance(employee_id):
    db, user = get_db(), current_user()
    emp = services.get_employee(db, employee_id)
    if emp is None:
        return jsonify(error="Not found"), 404
    if not services.can_view_employee(user, emp):
        return jsonify(error="Forbidden"), 403
    return jsonify(services.leave_balance(db, employee_id))


@bp.route("/leave", methods=["POST"])
@login_required
def leave_create():
    user = current_user()
    if user["employee_id"] is None:
        return jsonify(error="No employee record"), 400
    body = json_body()
    if body is None:
        return bad_body()
    try:
        new_id = services.create_leave(get_db(), user["employee_id"], body.get("start_date"), body.get("end_date"))
    except services.Conflict as exc:
        return jsonify(error=str(exc)), 409
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    row = get_db().execute("SELECT * FROM leave_requests WHERE id = ?", (new_id,)).fetchone()
    return jsonify(dict(row)), 201


@bp.route("/leave/<int:leave_id>/decision", methods=["POST"])
@roles_required("manager", "hr", "admin")
def leave_decision(leave_id):
    body = json_body()
    if body is None:
        return bad_body()
    if body.get("decision") not in ("approved", "rejected"):
        return jsonify(error="decision must be approved or rejected"), 400
    try:
        services.decide_leave(get_db(), current_user(), leave_id, body["decision"])
    except LookupError:
        return jsonify(error="Not found"), 404
    except PermissionError as exc:
        return jsonify(error=str(exc) or "Forbidden"), 403
    except services.Conflict as exc:
        return jsonify(error=str(exc)), 409
    return jsonify(id=leave_id, status=body["decision"])


@bp.route("/eos", methods=["POST"])
@roles_required("hr", "admin")
def eos():
    body = json_body()
    if body is None:
        return bad_body()
    employee_id = as_int(body.get("employee_id"))
    if employee_id is None:
        return jsonify(error="employee_id must be a number"), 400
    emp = services.get_employee(get_db(), employee_id)
    if emp is None:
        return jsonify(error="Employee not found"), 404
    try:
        return jsonify(services.calculate_eos(emp, body.get("end_date"), body.get("reason")))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
