from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from . import rules, services, throttle
from .auth import current_user, login_required, roles_required
from .db import get_db

bp = Blueprint("web", __name__)


@bp.app_context_processor
def inject_user():
    return {"user": current_user()}


@bp.route("/health")
def health():
    return "ok"


@bp.route("/")
def index():
    return redirect(url_for("web.employees"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        ip, username = request.remote_addr, request.form.get("username", "")
        if throttle.retry_after(ip, username):
            flash("Too many failed attempts. Try again later.", "error")
            return render_template("login.html"), 429
        row = get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if row and check_password_hash(row["password_hash"], request.form.get("password", "")):
            throttle.clear(ip, username)
            session.clear()
            session["user_id"] = row["id"]
            return redirect(url_for("web.employees"))
        throttle.record_failure(ip, username)
        flash("Invalid username or password", "error")
    return render_template("login.html")


@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("web.login"))


# ------------------------------------------------------------------ employees
@bp.route("/employees")
@login_required
def employees():
    query = request.args.get("q", "")
    rows = services.visible_employees(get_db(), current_user(), query)
    return render_template("employees.html", employees=rows, q=query)


@bp.route("/employees/<int:employee_id>")
@login_required
def employee_detail(employee_id):
    db, user = get_db(), current_user()
    emp = services.get_employee(db, employee_id)
    if emp is None:
        abort(404)
    if not services.can_view_employee(user, emp):
        abort(403)
    manager = services.get_employee(db, emp["manager_id"]) if emp["manager_id"] else None
    return render_template(
        "employee_detail.html",
        emp=emp,
        manager=manager,
        show_salary=services.can_view_salary(user, emp),
    )


@bp.route("/employees/new", methods=["GET", "POST"])
@roles_required("hr", "admin")
def employee_new():
    if request.method == "POST":
        try:
            new_id = services.create_employee(get_db(), request.form)
        except ValueError as exc:
            flash(str(exc), "error")
            return render_template("employee_form.html", emp=request.form, title="Add employee")
        flash("Employee saved", "ok")
        return redirect(url_for("web.employee_detail", employee_id=new_id))
    return render_template("employee_form.html", emp={}, title="Add employee")


@bp.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
@roles_required("hr", "admin")
def employee_edit(employee_id):
    db = get_db()
    emp = services.get_employee(db, employee_id)
    if emp is None:
        abort(404)
    if request.method == "POST":
        try:
            services.update_employee(db, employee_id, request.form)
        except ValueError as exc:
            flash(str(exc), "error")
            return render_template("employee_form.html", emp=request.form, title="Edit employee")
        flash("Employee saved", "ok")
        return redirect(url_for("web.employee_detail", employee_id=employee_id))
    return render_template("employee_form.html", emp=dict(emp), title="Edit employee")


# ---------------------------------------------------------------------- leave
@bp.route("/leave")
@login_required
def leave():
    db, user = get_db(), current_user()
    if user["employee_id"] is None:
        return render_template("leave.html", requests=[], balance=None)
    return render_template(
        "leave.html",
        requests=services.leave_for_employee(db, user["employee_id"]),
        balance=services.leave_balance(db, user["employee_id"]),
    )


@bp.route("/leave/new", methods=["GET", "POST"])
@login_required
def leave_new():
    user = current_user()
    if user["employee_id"] is None:
        abort(400)
    if request.method == "POST":
        try:
            services.create_leave(
                get_db(), user["employee_id"], request.form.get("start_date"), request.form.get("end_date")
            )
        except ValueError as exc:
            flash(str(exc), "error")
            return render_template("leave_form.html")
        flash("Leave request submitted", "ok")
        return redirect(url_for("web.leave"))
    return render_template("leave_form.html")


@bp.route("/leave/approvals")
@roles_required("manager", "hr", "admin")
def approvals():
    return render_template("approvals.html", requests=services.decidable_leave(get_db(), current_user()))


@bp.route("/leave/<int:leave_id>/<decision>", methods=["POST"])
@roles_required("manager", "hr", "admin")
def leave_decide(leave_id, decision):
    if decision not in ("approve", "reject"):
        abort(404)
    try:
        services.decide_leave(
            get_db(), current_user(), leave_id, "approved" if decision == "approve" else "rejected"
        )
    except LookupError:
        abort(404)
    except PermissionError:
        abort(403)
    except services.Conflict as exc:
        flash(str(exc), "error")
        return redirect(url_for("web.approvals"))
    flash(f"Request {decision}d", "ok")
    return redirect(url_for("web.approvals"))


# ---------------------------------------------------------------- end of service
@bp.route("/eos", methods=["GET", "POST"])
@roles_required("hr", "admin")
def eos():
    db = get_db()
    result = None
    if request.method == "POST":
        emp = services.get_employee(db, request.form.get("employee_id", type=int))
        if emp is None:
            flash("Choose an employee", "error")
        else:
            try:
                result = services.calculate_eos(emp, request.form.get("end_date"), request.form.get("reason"))
                result["name"] = emp["name_en"]
                result["reason_label"] = rules.EOS_REASONS[result["reason"]]
                result["end_date"] = request.form.get("end_date")
            except ValueError as exc:
                flash(str(exc), "error")
    employees_ = db.execute("SELECT id, name_en FROM employees ORDER BY name_en").fetchall()
    return render_template(
        "eos.html", employees=employees_, result=result, reasons=rules.EOS_REASONS, form=request.form
    )


# ----------------------------------------------------------------- iqama report
@bp.route("/reports/iqama")
@roles_required("hr", "admin")
def iqama_report():
    return render_template("iqama.html", employees=services.iqama_expiring(get_db()))
