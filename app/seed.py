"""Fictional demo data. Every person, ID number and password here is made up."""
from werkzeug.security import generate_password_hash

DEMO_PASSWORD = "Passw0rd!"

# id, name_en, name_ar, national_id, is_saudi, hire_date, title, dept, manager_id,
# basic, housing, transport, iqama_expiry
EMPLOYEES = [
    (1, "Abdullah Al-Otaibi", "عبدالله العتيبي", "1012345678", 1, "2016-01-10", "Engineering Manager", "Engineering", None, 18000, 4500, 1500, None),
    (2, "Noura Al-Shehri", "نورة الشهري", "1023456789", 1, "2018-06-01", "HR Manager", "HR", None, 16000, 4000, 1200, None),
    (3, "Omar Hassan", "عمر حسن", "2034567891", 0, "2021-09-15", "QA Engineer", "Engineering", 1, 9000, 2250, 800, "2027-01-20"),
    (4, "Khalid Al-Dosari", "خالد الدوسري", "1045678912", 1, "2020-02-01", "Software Developer", "Engineering", 1, 12000, 3000, 1000, None),
    (5, "Mariam Al-Ghamdi", "مريم الغامدي", "1056789123", 1, "2023-05-01", "Software Developer", "Engineering", 1, 10000, 2500, 900, None),
    (6, "Ahmed Khan", "أحمد خان", "2067891234", 0, "2014-04-01", "Senior Accountant", "Finance", 2, 11000, 2750, 900, "2026-12-30"),
    (7, "Layla Al-Mutairi", "ليلى المطيري", "1078912345", 1, "2022-01-02", "Recruiter", "HR", 2, 8000, 2000, 700, None),
    (8, "Yousef Ibrahim", "يوسف إبراهيم", "2089123456", 0, "2025-08-01", "Support Engineer", "Engineering", 1, 7000, 1750, 600, "2028-03-15"),
]

# username, role, employee_id
USERS = [
    ("admin", "admin", None),
    ("hr", "hr", 2),
    ("manager", "manager", 1),
    ("employee", "employee", 4),
    ("employee2", "employee", 5),
]


def seed(db):
    if db.execute("SELECT COUNT(*) FROM employees").fetchone()[0]:
        return
    for row in EMPLOYEES:
        db.execute(
            "INSERT INTO employees (id, name_en, name_ar, national_id, is_saudi, hire_date, job_title,"
            " department, manager_id, basic_salary, housing_allowance, transport_allowance, iqama_expiry)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            row,
        )
    pw = generate_password_hash(DEMO_PASSWORD)
    for username, role, emp_id in USERS:
        db.execute(
            "INSERT INTO users (username, password_hash, role, employee_id) VALUES (?,?,?,?)",
            (username, pw, role, emp_id),
        )
    db.commit()
