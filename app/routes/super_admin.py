from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    session,
    flash
)

from app.models.database import get_db_connection


super_admin = Blueprint("super_admin", __name__)


# SUPER ADMIN DASHBOARD
@super_admin.route("/super-admin-dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "SUPER_ADMIN":
        return "Access denied.", 403

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.")
        return redirect(url_for("auth.login"))

    cursor = connection.cursor(dictionary=True)

    try:

        # USER STATISTICS
        cursor.execute("""
            SELECT
                COUNT(*) AS total_users,

                SUM(CASE
                    WHEN role = 'CITIZEN'
                    THEN 1 ELSE 0
                END) AS total_citizens,

                SUM(CASE
                    WHEN role = 'OFFICIAL'
                    THEN 1 ELSE 0
                END) AS total_officials

            FROM Users
        """)

        user_stats = cursor.fetchone()

        # COMPLAINT STATISTICS
        cursor.execute("""
            SELECT
                COUNT(*) AS total_complaints,

                SUM(CASE
                    WHEN status = 'REPORTED'
                    THEN 1 ELSE 0
                END) AS reported,

                SUM(CASE
                    WHEN status = 'VERIFIED'
                    THEN 1 ELSE 0
                END) AS verified,

                SUM(CASE
                    WHEN status = 'IN_PROGRESS'
                    THEN 1 ELSE 0
                END) AS in_progress,

                SUM(CASE
                    WHEN status IN ('COMPLETED', 'CLOSURE_VERIFIED')
                    THEN 1 ELSE 0
                END) AS resolved,

                SUM(CASE
                    WHEN status = 'REJECTED'
                    THEN 1 ELSE 0
                END) AS rejected

            FROM Complaints
        """)

        complaint_stats = cursor.fetchone()

        # DEPARTMENT COUNT
        cursor.execute("""
            SELECT COUNT(*) AS total_departments
            FROM Departments
        """)

        department_stats = cursor.fetchone()

        # CATEGORY COUNT
        cursor.execute("""
            SELECT COUNT(*) AS total_categories
            FROM Issue_Categories
        """)

        category_stats = cursor.fetchone()

        return render_template(
            "super_admin_dashboard.html",
            user_stats=user_stats,
            complaint_stats=complaint_stats,
            department_stats=department_stats,
            category_stats=category_stats
        )

    finally:
        cursor.close()
        connection.close()