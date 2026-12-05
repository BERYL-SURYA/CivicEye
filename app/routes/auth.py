from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from app.models.database import get_db_connection


auth = Blueprint("auth", __name__)


# CITIZEN REGISTRATION
@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form["full_name"]
        email = request.form["email"]
        phone = request.form.get("phone") or None
        password = request.form["password"]

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("auth.register"))

        password_hash = generate_password_hash(password)

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.")
            return redirect(url_for("auth.register"))

        cursor = connection.cursor()

        try:

            query = """
                INSERT INTO Users
                (full_name, email, phone, password_hash, role)
                VALUES (%s, %s, %s, %s, 'CITIZEN')
            """

            cursor.execute(
                query,
                (full_name, email, phone, password_hash)
            )

            user_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO Citizens (user_id) VALUES (%s)",
                (user_id,)
            )

            connection.commit()

            flash("Registration successful! Please login.")

            return redirect(url_for("auth.login"))

        except Exception as error:

            connection.rollback()

            print("Registration Error:", error)

            flash("Email or phone number already exists.")

        finally:

            cursor.close()
            connection.close()

    return render_template("register.html")


# USER LOGIN
@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        connection = get_db_connection()

        if connection is None:
            flash("Database connection failed.")
            return redirect(url_for("auth.login"))

        cursor = connection.cursor(dictionary=True)

        try:

            cursor.execute(
                "SELECT * FROM Users WHERE email = %s",
                (email,)
            )

            user = cursor.fetchone()

            if user and user["is_active"] and check_password_hash(
                user["password_hash"], password
            ):

                session.clear()

                session["user_id"] = user["user_id"]
                session["full_name"] = user["full_name"]
                session["role"] = user["role"]

                # ROLE-BASED REDIRECTION
                if user["role"] == "CITIZEN":
                    return redirect(url_for("auth.dashboard"))

                elif user["role"] == "OFFICIAL":
                    return redirect(url_for("auth.official_dashboard"))

                elif user["role"] == "SUPER_ADMIN":
                    return redirect(url_for("super_admin.dashboard"))

                elif user["role"] == "WORKER":
                    return "Worker Dashboard is coming soon."

            flash("Invalid email or password.")

        finally:

            cursor.close()
            connection.close()

    return render_template("login.html")



# CITIZEN DASHBOARD
@auth.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]
    role = session["role"]

    if role != "CITIZEN":
        return "Access denied."

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.")
        return redirect(url_for("auth.login"))

    cursor = connection.cursor(dictionary=True)

    try:

        # COMPLAINT STATISTICS
        cursor.execute("""
            SELECT
                COUNT(*) AS total,

                SUM(CASE
                    WHEN status IN ('REPORTED', 'VERIFIED', 'ASSIGNED')
                    THEN 1 ELSE 0
                END) AS pending,

                SUM(CASE
                    WHEN status = 'IN_PROGRESS'
                    THEN 1 ELSE 0
                END) AS in_progress,

                SUM(CASE
                    WHEN status IN ('COMPLETED', 'CLOSURE_VERIFIED')
                    THEN 1 ELSE 0
                END) AS resolved

            FROM Complaints
            WHERE citizen_user_id = %s
        """, (user_id,))

        stats = cursor.fetchone()

        # RECENT COMPLAINTS
        cursor.execute("""
            SELECT
                c.complaint_id,
                c.complaint_number,
                c.description,
                c.status,
                c.created_at,
                ic.category_name

            FROM Complaints c

            LEFT JOIN Issue_Categories ic
                ON c.category_id = ic.category_id

            WHERE c.citizen_user_id = %s

            ORDER BY c.created_at DESC

            LIMIT 5
        """, (user_id,))

        complaints = cursor.fetchall()

        return render_template(
            "citizen_dashboard.html",
            stats=stats,
            complaints=complaints
        )

    finally:
        cursor.close()
        connection.close()


# OFFICIAL DASHBOARD
@auth.route("/official-dashboard")
def official_dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "OFFICIAL":
        return "Access denied."

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.")
        return redirect(url_for("auth.login"))

    cursor = connection.cursor(dictionary=True)

    try:

        # OVERALL COMPLAINT STATISTICS
        cursor.execute("""
            SELECT
                COUNT(*) AS total,

                SUM(CASE
                    WHEN status = 'REPORTED'
                    THEN 1 ELSE 0
                END) AS reported,

                SUM(CASE
                    WHEN status = 'IN_PROGRESS'
                    THEN 1 ELSE 0
                END) AS in_progress,

                SUM(CASE
                    WHEN status IN ('COMPLETED', 'CLOSURE_VERIFIED')
                    THEN 1 ELSE 0
                END) AS completed

            FROM Complaints
        """)

        stats = cursor.fetchone()

        # RECENT COMPLAINTS
        cursor.execute("""
            SELECT
                c.complaint_id,
                c.complaint_number,
                c.description,
                c.status,
                c.priority,
                c.created_at,
                ic.category_name,
                d.department_name

            FROM Complaints c

            LEFT JOIN Issue_Categories ic
                ON c.category_id = ic.category_id

            LEFT JOIN Departments d
                ON c.department_id = d.department_id

            ORDER BY c.created_at DESC

            LIMIT 10
        """)

        complaints = cursor.fetchall()

        # DEPARTMENT FILTER OPTIONS
        cursor.execute("""
            SELECT department_id, department_name
            FROM Departments
            ORDER BY department_name
        """)

        departments = cursor.fetchall()

        return render_template(
            "official_dashboard.html",
            stats=stats,
            complaints=complaints,
            departments=departments
        )

    finally:
        cursor.close()
        connection.close()


# LOGOUT
@auth.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out.")

    return redirect(url_for("auth.login"))