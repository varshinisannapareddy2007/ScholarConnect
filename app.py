
import os

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)
from psycopg.rows import dict_row
from database.db import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret-key")


# CLOSE DATABASE RESOURCES
def close_resources(connection, cursor):
    if cursor:
        cursor.close()

    if connection and not connection.closed:
        connection.close()


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# STUDENT REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([full_name, email, password, confirm_password]):
            flash("Please fill in all fields.")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.")
            return redirect(url_for("register"))

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            hashed_password = generate_password_hash(password)

            cursor.execute(
                """
                INSERT INTO public.students (full_name, email, password)
                VALUES (%s, %s, %s)
                """,
                (full_name, email, hashed_password)
            )

            connection.commit()
            flash("Account created successfully!")
            return redirect(url_for("login"))

        except Exception as error:
            if connection:
                connection.rollback()

            print("Registration error:", error)
            flash("Registration failed. This email may already be registered.")

        finally:
            close_resources(connection, cursor)

    return render_template("register.html")


# STUDENT LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor(row_factory=dict_row)

            cursor.execute(
                """
                SELECT id, full_name, email, password
                FROM public.students
                WHERE LOWER(TRIM(email)) = LOWER(TRIM(%s))
                """,
                (email,)
            )

            student = cursor.fetchone()

            print("Student found:", student is not None)

            if student:
                password_matches = check_password_hash(
                    student["password"], password
                )

                print("Password matches:", password_matches)

                if password_matches:
                    session.clear()
                    session["student_id"] = student["id"]
                    session["student_name"] = student["full_name"]

                    flash("Login successful!")
                    return redirect(url_for("dashboard"))

            flash("Invalid email or password.")

        except Exception as error:
            print("Login error:", error)
            flash("Unable to log in. Please try again.")

        finally:
            close_resources(connection, cursor)

    return render_template("login.html")


# STUDENT DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "student_id" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")


# FIND AND SEARCH SCHOLARSHIPS
@app.route("/scholarships")
def scholarships():
    if "student_id" not in session:
        return redirect(url_for("login"))

    search = request.args.get("search", "").strip()

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(row_factory=dict_row)

        cursor.execute(
            """
            SELECT *
            FROM public.scholarships
            WHERE title ILIKE %s OR provider ILIKE %s
            ORDER BY deadline ASC NULLS LAST
            """,
            (f"%{search}%", f"%{search}%")
        )

        scholarship_list = cursor.fetchall()

        return render_template(
            "scholarships.html",
            scholarships=scholarship_list,
            search=search
        )

    except Exception as error:
        print("Scholarship error:", error)
        return "Unable to load scholarships."

    finally:
        close_resources(connection, cursor)


# SAVE SCHOLARSHIP
@app.route("/save-scholarship/<int:scholarship_id>", methods=["POST"])
def save_scholarship(scholarship_id):
    if "student_id" not in session:
        return redirect(url_for("login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO public.saved_scholarships
                (student_id, scholarship_id)
            VALUES (%s, %s)
            ON CONFLICT (student_id, scholarship_id) DO NOTHING
            """,
            (session["student_id"], scholarship_id)
        )

        connection.commit()

        if cursor.rowcount == 1:
            flash("Scholarship saved successfully!")
        else:
            flash("This scholarship is already saved.")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Save error:", error)
        flash("Unable to save scholarship.")

    finally:
        close_resources(connection, cursor)

    return redirect(url_for("scholarships"))


# VIEW SAVED SCHOLARSHIPS
@app.route("/saved")
def saved():
    if "student_id" not in session:
        return redirect(url_for("login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(row_factory=dict_row)

        cursor.execute(
            """
            SELECT scholarships.*
            FROM public.saved_scholarships
            JOIN public.scholarships
                ON saved_scholarships.scholarship_id = scholarships.id
            WHERE saved_scholarships.student_id = %s
            ORDER BY saved_scholarships.saved_at DESC
            """,
            (session["student_id"],)
        )

        saved_list = cursor.fetchall()

        return render_template("saved.html", scholarships=saved_list)

    except Exception as error:
        print("Saved error:", error)
        return "Unable to load saved scholarships."

    finally:
        close_resources(connection, cursor)


# REMOVE SAVED SCHOLARSHIP
@app.route("/remove-scholarship/<int:scholarship_id>", methods=["POST"])
def remove_scholarship(scholarship_id):
    if "student_id" not in session:
        return redirect(url_for("login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            DELETE FROM public.saved_scholarships
            WHERE student_id = %s AND scholarship_id = %s
            """,
            (session["student_id"], scholarship_id)
        )

        connection.commit()
        flash("Scholarship removed successfully!")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Remove error:", error)
        flash("Unable to remove scholarship.")

    finally:
        close_resources(connection, cursor)

    return redirect(url_for("saved"))


# APPLY FOR SCHOLARSHIP
@app.route("/apply-scholarship/<int:scholarship_id>", methods=["POST"])
def apply_scholarship(scholarship_id):
    if "student_id" not in session:
        return redirect(url_for("login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT id FROM public.scholarships WHERE id = %s",
            (scholarship_id,)
        )

        scholarship = cursor.fetchone()

        if not scholarship:
            flash("Scholarship not found.")
            return redirect(url_for("scholarships"))

        cursor.execute(
            """
            INSERT INTO public.applications (student_id, scholarship_id)
            VALUES (%s, %s)
            ON CONFLICT (student_id, scholarship_id) DO NOTHING
            """,
            (session["student_id"], scholarship_id)
        )

        connection.commit()

        if cursor.rowcount == 1:
            flash("Application submitted successfully!")
        else:
            flash("You have already applied.")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Application error:", error)
        flash("Unable to submit application.")

    finally:
        close_resources(connection, cursor)

    return redirect(url_for("scholarships"))


# VIEW MY APPLICATIONS
@app.route("/applications")
def applications():
    if "student_id" not in session:
        return redirect(url_for("login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(row_factory=dict_row)

        cursor.execute(
            """
            SELECT
                scholarships.title,
                scholarships.provider,
                scholarships.amount,
                applications.application_date,
                applications.status
            FROM public.applications
            JOIN public.scholarships
                ON applications.scholarship_id = scholarships.id
            WHERE applications.student_id = %s
            ORDER BY applications.application_date DESC
            """,
            (session["student_id"],)
        )

        application_list = cursor.fetchall()

        return render_template(
            "applications.html",
            applications=application_list
        )

    except Exception as error:
        print("Applications error:", error)
        return "Unable to load applications."

    finally:
        close_resources(connection, cursor)


# MY PROFILE
@app.route("/profile")
def profile():
    if "student_id" not in session:
        return redirect(url_for("login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(row_factory=dict_row)

        cursor.execute(
            """
            SELECT id, full_name, email, created_at
            FROM public.students
            WHERE id = %s
            """,
            (session["student_id"],)
        )

        student = cursor.fetchone()

        if not student:
            return redirect(url_for("logout"))

        return render_template("profile.html", student=student)

    except Exception as error:
        print("Profile error:", error)
        return "Unable to load profile."

    finally:
        close_resources(connection, cursor)


# ADMIN LOGIN
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor(row_factory=dict_row)

            cursor.execute(
                """
                SELECT id, full_name, email, password
                FROM public.admins
                WHERE LOWER(TRIM(email)) = LOWER(TRIM(%s))
                """,
                (email,)
            )

            admin = cursor.fetchone()

            print("Admin found:", admin is not None)

            if admin:
                password_matches = check_password_hash(
                    admin["password"], password
                )

                print("Admin password matches:", password_matches)

                if password_matches:
                    session.clear()
                    session["admin_id"] = admin["id"]
                    session["admin_name"] = admin["full_name"]

                    flash("Admin login successful!")
                    return redirect(url_for("admin_dashboard"))

            flash("Invalid admin email or password.")

        except Exception as error:
            print("Admin login error:", error)
            flash("Unable to log in. Please try again.")

        finally:
            close_resources(connection, cursor)

    return render_template("admin_login.html")


# ADMIN DASHBOARD
@app.route("/admin-dashboard")
def admin_dashboard():
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(row_factory=dict_row)

        cursor.execute("SELECT COUNT(*) AS total FROM public.students")
        total_students = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM public.scholarships")
        total_scholarships = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM public.applications")
        total_applications = cursor.fetchone()["total"]

        cursor.execute(
            """
            SELECT COUNT(*) AS total
            FROM public.applications
            WHERE status = 'Pending'
            """
        )
        pending_applications = cursor.fetchone()["total"]

        return render_template(
            "admin_dashboard.html",
            admin_name=session.get("admin_name"),
            total_students=total_students,
            total_scholarships=total_scholarships,
            total_applications=total_applications,
            pending_applications=pending_applications
        )

    except Exception as error:
        print("Dashboard statistics error:", error)
        flash("Unable to load dashboard statistics.")
        return redirect(url_for("admin_login"))

    finally:
        close_resources(connection, cursor)


# ADMIN MANAGE SCHOLARSHIPS
@app.route("/admin-scholarships", methods=["GET", "POST"])
def admin_scholarships():
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(row_factory=dict_row)

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            provider = request.form.get("provider", "").strip()
            amount = request.form.get("amount") or None
            deadline = request.form.get("deadline") or None
            eligibility = request.form.get("eligibility", "").strip()
            description = request.form.get("description", "").strip()

            if not title:
                flash("Scholarship title is required.")
                return redirect(url_for("admin_scholarships"))

            cursor.execute(
                """
                INSERT INTO public.scholarships
                    (title, provider, amount, deadline, eligibility, description)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (title, provider, amount, deadline, eligibility, description)
            )

            connection.commit()
            flash("Scholarship added successfully!")
            return redirect(url_for("admin_scholarships"))

        cursor.execute(
            "SELECT * FROM public.scholarships ORDER BY id DESC"
        )
        scholarship_list = cursor.fetchall()

        return render_template(
            "admin_scholarships.html",
            scholarships=scholarship_list
        )

    except Exception as error:
        if connection:
            connection.rollback()

        print("Admin scholarships error:", error)
        flash("Unable to manage scholarships. Please try again.")
        return redirect(url_for("admin_dashboard"))

    finally:
        close_resources(connection, cursor)


# EDIT SCHOLARSHIP
@app.route("/edit-scholarship/<int:scholarship_id>", methods=["GET", "POST"])
def edit_scholarship(scholarship_id):
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(row_factory=dict_row)

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            provider = request.form.get("provider", "").strip()
            amount = request.form.get("amount") or None
            deadline = request.form.get("deadline") or None
            eligibility = request.form.get("eligibility", "").strip()
            description = request.form.get("description", "").strip()

            if not title:
                flash("Scholarship title is required.")
                return redirect(
                    url_for("edit_scholarship", scholarship_id=scholarship_id)
                )

            cursor.execute(
                """
                UPDATE public.scholarships
                SET title = %s,
                    provider = %s,
                    amount = %s,
                    deadline = %s,
                    eligibility = %s,
                    description = %s
                WHERE id = %s
                """,
                (
                    title, provider, amount, deadline,
                    eligibility, description, scholarship_id
                )
            )

            connection.commit()
            flash("Scholarship updated successfully!")
            return redirect(url_for("admin_scholarships"))

        cursor.execute(
            "SELECT * FROM public.scholarships WHERE id = %s",
            (scholarship_id,)
        )

        scholarship = cursor.fetchone()

        if not scholarship:
            flash("Scholarship not found.")
            return redirect(url_for("admin_scholarships"))

        return render_template(
            "edit_scholarship.html",
            scholarship=scholarship
        )

    except Exception as error:
        if connection:
            connection.rollback()

        print("Edit scholarship error:", error)
        flash("Unable to edit scholarship.")
        return redirect(url_for("admin_scholarships"))

    finally:
        close_resources(connection, cursor)


# DELETE SCHOLARSHIP
@app.route("/delete-scholarship/<int:scholarship_id>", methods=["POST"])
def delete_scholarship(scholarship_id):
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            "DELETE FROM public.scholarships WHERE id = %s",
            (scholarship_id,)
        )

        connection.commit()

        if cursor.rowcount:
            flash("Scholarship deleted successfully!")
        else:
            flash("Scholarship not found.")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Delete scholarship error:", error)
        flash("Unable to delete scholarship. It may be saved or applied by a student.")

    finally:
        close_resources(connection, cursor)

    return redirect(url_for("admin_scholarships"))


# ADMIN VIEW STUDENTS
@app.route("/admin-students")
def admin_students():
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(row_factory=dict_row)

        cursor.execute(
            """
            SELECT id, full_name, email, created_at
            FROM public.students
            ORDER BY id DESC
            """
        )

        students = cursor.fetchall()

        return render_template(
            "admin_students.html",
            students=students
        )

    except Exception as error:
        print("Admin students error:", error)
        flash("Unable to load student details.")
        return redirect(url_for("admin_dashboard"))

    finally:
        close_resources(connection, cursor)


# ADMIN VIEW APPLICATIONS
@app.route("/admin-applications")
def admin_applications():
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(row_factory=dict_row)

        cursor.execute(
            """
            SELECT
                applications.id,
                students.full_name,
                students.email,
                scholarships.title,
                applications.application_date,
                applications.status
            FROM public.applications
            JOIN public.students
                ON applications.student_id = students.id
            JOIN public.scholarships
                ON applications.scholarship_id = scholarships.id
            ORDER BY applications.application_date DESC
            """
        )

        application_list = cursor.fetchall()

        return render_template(
            "admin_applications.html",
            applications=application_list
        )

    except Exception as error:
        print("Admin applications error:", error)
        flash("Unable to load applications.")
        return redirect(url_for("admin_dashboard"))

    finally:
        close_resources(connection, cursor)


# UPDATE APPLICATION STATUS
@app.route(
    "/update-application-status/<int:application_id>",
    methods=["POST"]
)
def update_application_status(application_id):
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    status = request.form.get("status")

    if status not in ["Pending", "Approved", "Rejected"]:
        flash("Invalid application status.")
        return redirect(url_for("admin_applications"))

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE public.applications
            SET status = %s
            WHERE id = %s
            """,
            (status, application_id)
        )

        connection.commit()
        flash("Application status updated successfully!")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Update status error:", error)
        flash("Unable to update application status.")

    finally:
        close_resources(connection, cursor)

    return redirect(url_for("admin_applications"))


# ADMIN LOGOUT
@app.route("/admin-logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


# STUDENT LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# RUN APPLICATION
if __name__ == "__main__":
    app.run(debug=True)
