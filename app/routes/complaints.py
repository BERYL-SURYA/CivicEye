import os
import uuid

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    current_app,
    send_from_directory,
    abort
)

from werkzeug.utils import secure_filename

from app.models.database import get_db_connection
from app.services.constituency_service import find_constituency


complaints = Blueprint("complaints", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


# CHECK ALLOWED IMAGE EXTENSIONS

def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# =====================================================
# CITIZEN - REPORT ISSUE
# =====================================================

@complaints.route("/report-issue", methods=["GET", "POST"])
def report_issue():

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "CITIZEN":
        return "Access denied.", 403

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.")
        return redirect(url_for("auth.dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:

        # FETCH ISSUE CATEGORIES

        cursor.execute("""
            SELECT category_id, category_name
            FROM Issue_Categories
            ORDER BY category_name
        """)

        categories = cursor.fetchall()

        if request.method == "POST":

            category_id = request.form.get("category_id")
            description = request.form.get("description", "").strip()
            latitude = request.form.get("latitude")
            longitude = request.form.get("longitude")
            image = request.files.get("image")

            # VALIDATE CATEGORY AND DESCRIPTION

            if not category_id or not description:

                flash("Please select a category and enter a description.")

                return render_template(
                    "report_issue.html",
                    categories=categories
                )

            # VALIDATE LOCATION

            if not latitude or not longitude:

                flash("Please capture your GPS location.")

                return render_template(
                    "report_issue.html",
                    categories=categories
                )

            try:

                latitude = float(latitude)
                longitude = float(longitude)

                if not (-90 <= latitude <= 90):
                    raise ValueError()

                if not (-180 <= longitude <= 180):
                    raise ValueError()

            except ValueError:

                flash("Invalid GPS coordinates.")

                return render_template(
                    "report_issue.html",
                    categories=categories
                )

            # VALIDATE CATEGORY

            cursor.execute("""
                SELECT category_id
                FROM Issue_Categories
                WHERE category_id = %s
            """, (category_id,))

            if not cursor.fetchone():

                flash("Invalid issue category.")

                return render_template(
                    "report_issue.html",
                    categories=categories
                )

            # VALIDATE IMAGE

            if not image or image.filename == "":

                flash("Please upload an image of the issue.")

                return render_template(
                    "report_issue.html",
                    categories=categories
                )

            if not allowed_file(image.filename):

                flash("Only PNG, JPG, JPEG and WEBP images are allowed.")

                return render_template(
                    "report_issue.html",
                    categories=categories
                )

            # FIND PILOT CITY

            cursor.execute("""
                SELECT city_id
                FROM Cities
                WHERE city_name = 'Coimbatore'
                AND state = 'Tamil Nadu'
                LIMIT 1
            """)

            city = cursor.fetchone()

            if not city:

                flash("Coimbatore city data was not found in the database.")

                return render_template(
                    "report_issue.html",
                    categories=categories
                )

            # DETECT ASSEMBLY CONSTITUENCY

            detected_constituency = find_constituency(
                latitude,
                longitude
            )

            constituency_id = None

            if detected_constituency:

                cursor.execute("""
                    SELECT constituency_id
                    FROM Assembly_Constituencies
                    WHERE constituency_number = %s
                """, (
                    detected_constituency["constituency_number"],
                ))

                constituency = cursor.fetchone()

                if constituency:

                    constituency_id = constituency["constituency_id"]

            # FIND RESPONSIBLE DEPARTMENT

            cursor.execute("""
                SELECT department_id
                FROM Category_Departments
                WHERE category_id = %s
                LIMIT 1
            """, (category_id,))

            department = cursor.fetchone()

            department_id = (
                department["department_id"] if department else None
            )

            # GENERATE COMPLAINT NUMBER

            complaint_number = "CE-" + uuid.uuid4().hex[:10].upper()

            # SAVE UPLOADED IMAGE

            upload_folder = os.path.abspath(
                os.path.join(current_app.root_path, "..", "uploads")
            )

            os.makedirs(upload_folder, exist_ok=True)

            extension = image.filename.rsplit(".", 1)[1].lower()

            filename = secure_filename(
                uuid.uuid4().hex + "." + extension
            )

            image_path = os.path.join(upload_folder, filename)

            image.save(image_path)

            try:

                # INSERT COMPLAINT

                cursor.execute("""
                    INSERT INTO Complaints
                    (
                        complaint_number,
                        citizen_user_id,
                        category_id,
                        department_id,
                        city_id,
                        constituency_id,
                        description,
                        latitude,
                        longitude,
                        status,
                        location_resolution_status
                    )

                    VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s, %s,
                        'REPORTED', 'PENDING'
                    )
                """, (
                    complaint_number,
                    session["user_id"],
                    category_id,
                    department_id,
                    city["city_id"],
                    constituency_id,
                    description,
                    latitude,
                    longitude
                ))

                complaint_id = cursor.lastrowid

                # INSERT COMPLAINT IMAGE

                cursor.execute("""
                    INSERT INTO Complaint_Images
                    (complaint_id, image_path)
                    VALUES (%s, %s)
                """, (
                    complaint_id,
                    filename
                ))

                connection.commit()

                flash(
                    f"Complaint submitted successfully! "
                    f"Your Complaint ID is {complaint_number}"
                )

                return redirect(url_for("auth.dashboard"))

            except Exception:

                connection.rollback()

                if os.path.exists(image_path):
                    os.remove(image_path)

                raise

        return render_template(
            "report_issue.html",
            categories=categories
        )

    finally:

        cursor.close()
        connection.close()


# =====================================================
# OFFICIAL - VIEW COMPLAINT DETAILS
# =====================================================

@complaints.route("/official/complaint/<int:complaint_id>")
def official_complaint_details(complaint_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "OFFICIAL":
        return "Access denied.", 403

    connection = get_db_connection()

    if connection is None:

        flash("Database connection failed.")

        return redirect(
            url_for("auth.official_dashboard")
        )

    cursor = connection.cursor(dictionary=True)

    try:

        # FETCH COMPLAINT DETAILS

        cursor.execute("""
            SELECT
                c.*,
                ic.category_name,
                d.department_name,
                u.full_name AS citizen_name,
                u.phone AS citizen_phone,
                city.city_name,
                ac.constituency_name

            FROM Complaints c

            LEFT JOIN Issue_Categories ic
                ON c.category_id = ic.category_id

            LEFT JOIN Departments d
                ON c.department_id = d.department_id

            LEFT JOIN Users u
                ON c.citizen_user_id = u.user_id

            LEFT JOIN Cities city
                ON c.city_id = city.city_id

            LEFT JOIN Assembly_Constituencies ac
                ON c.constituency_id = ac.constituency_id

            WHERE c.complaint_id = %s
        """, (complaint_id,))

        complaint = cursor.fetchone()

        if not complaint:
            abort(404)

        # FETCH COMPLAINT IMAGES

        cursor.execute("""
            SELECT
                image_id,
                image_path,
                uploaded_at

            FROM Complaint_Images

            WHERE complaint_id = %s
        """, (complaint_id,))

        images = cursor.fetchall()

        return render_template(
            "official_complaint_details.html",
            complaint=complaint,
            images=images
        )

    finally:

        cursor.close()
        connection.close()


# =====================================================
# OFFICIAL - VIEW UPLOADED COMPLAINT IMAGES
# =====================================================

@complaints.route("/uploads/<filename>")
def uploaded_file(filename):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "OFFICIAL":
        return "Access denied.", 403

    upload_folder = os.path.abspath(
        os.path.join(current_app.root_path, "..", "uploads")
    )

    return send_from_directory(
        upload_folder,
        filename
    )



# VERIFY COMPLAINT
@complaints.route("/official/complaint/<int:complaint_id>/verify", methods=["POST"])
def verify_complaint(complaint_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "OFFICIAL":
        return "Access denied.", 403

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed.", 500

    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT status
            FROM Complaints
            WHERE complaint_id = %s
        """, (complaint_id,))

        result = cursor.fetchone()

        if not result or result[0] != "REPORTED":
            return "Complaint cannot be verified.", 400

        old_status = result[0]
        new_status = "VERIFIED"

        cursor.execute("""
            UPDATE Complaints
            SET status = %s
            WHERE complaint_id = %s
        """, (new_status, complaint_id))

        record_status_history(
            cursor,
            complaint_id,
            old_status,
            new_status,
            session["user_id"],
            "Complaint verified by official."
        )

        connection.commit()

        flash("Complaint verified successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

    return redirect(
        url_for(
            "complaints.official_complaint_details",
            complaint_id=complaint_id
        )
    )




# REJECT COMPLAINT
@complaints.route("/official/complaint/<int:complaint_id>/reject", methods=["POST"])
def reject_complaint(complaint_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "OFFICIAL":
        return "Access denied.", 403

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed.", 500

    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT status
            FROM Complaints
            WHERE complaint_id = %s
        """, (complaint_id,))

        result = cursor.fetchone()

        if not result or result[0] != "REPORTED":
            return "Complaint cannot be rejected.", 400

        old_status = result[0]
        new_status = "REJECTED"

        cursor.execute("""
            UPDATE Complaints
            SET status = %s
            WHERE complaint_id = %s
        """, (new_status, complaint_id))

        record_status_history(
            cursor,
            complaint_id,
            old_status,
            new_status,
            session["user_id"],
            "Complaint rejected by official."
        )

        connection.commit()

        flash("Complaint rejected successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

    return redirect(
        url_for(
            "complaints.official_complaint_details",
            complaint_id=complaint_id
        )
    )


# =====================================================
# OFFICIAL - UPDATE COMPLAINT STATUS
# =====================================================

@complaints.route(
    "/official/complaint/<int:complaint_id>/update-status",
    methods=["POST"]
)
def update_complaint_status(complaint_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "OFFICIAL":
        return "Access denied.", 403

    new_status = request.form.get("status")

    allowed_transitions = {
        "VERIFIED": "IN_PROGRESS",
        "IN_PROGRESS": "COMPLETED",
        "COMPLETED": "CLOSURE_VERIFIED"
    }

    if new_status not in allowed_transitions.values():
        return "Invalid status.", 400

    connection = get_db_connection()

    if connection is None:
        return "Database connection failed.", 500

    cursor = connection.cursor()

    try:

        cursor.execute("""
            SELECT status
            FROM Complaints
            WHERE complaint_id = %s
        """, (complaint_id,))

        result = cursor.fetchone()

        if not result:
            return "Complaint not found.", 404

        old_status = result[0]

        if allowed_transitions.get(old_status) != new_status:
            return "Invalid status transition.", 400

        cursor.execute("""
            UPDATE Complaints
            SET status = %s
            WHERE complaint_id = %s
        """, (new_status, complaint_id))

        record_status_history(
            cursor,
            complaint_id,
            old_status,
            new_status,
            session["user_id"],
            "Complaint status updated by official."
        )

        connection.commit()

        flash("Complaint status updated successfully!")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

    return redirect(
        url_for(
            "complaints.official_complaint_details",
            complaint_id=complaint_id
        )
    )

# =====================================================
# RECORD COMPLAINT STATUS HISTORY
# =====================================================

def record_status_history(
    cursor,
    complaint_id,
    old_status,
    new_status,
    changed_by,
    remarks=None
):

    cursor.execute("""
        INSERT INTO Complaint_Status_History
        (
            complaint_id,
            old_status,
            new_status,
            changed_by,
            remarks
        )
        VALUES (%s, %s, %s, %s, %s)
    """, (
        complaint_id,
        old_status,
        new_status,
        changed_by,
        remarks
    ))
# CITIZEN COMPLAINT TRACKING
@complaints.route("/citizen/complaint/<int:complaint_id>/track")
def track_complaint(complaint_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if session.get("role") != "CITIZEN":
        return "Access denied."

    user_id = session["user_id"]

    connection = get_db_connection()

    if connection is None:
        flash("Database connection failed.")
        return redirect(url_for("auth.dashboard"))

    cursor = connection.cursor(dictionary=True)

    try:

        # FETCH COMPLAINT DETAILS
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

            WHERE c.complaint_id = %s
            AND c.citizen_user_id = %s
        """, (complaint_id, user_id))

        complaint = cursor.fetchone()

        if complaint is None:
            flash("Complaint not found.")
            return redirect(url_for("auth.dashboard"))

        # FETCH COMPLAINT STATUS HISTORY
        cursor.execute("""
            SELECT
                h.old_status,
                h.new_status,
                h.remarks,
                h.changed_at,
                u.full_name AS changed_by_name

            FROM Complaint_Status_History h

            LEFT JOIN Users u
                ON h.changed_by = u.user_id

            WHERE h.complaint_id = %s

            ORDER BY h.changed_at ASC
        """, (complaint_id,))

        history = cursor.fetchall()

        return render_template(
            "citizen_complaint_tracking.html",
            complaint=complaint,
            history=history
        )

    finally:
        cursor.close()
        connection.close()