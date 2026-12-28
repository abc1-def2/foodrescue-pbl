import csv
import io
from flask import Flask, Response, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from database import get_db_connection

app = Flask(__name__)
app.secret_key = "foodrescue_dev_secret_key"  # Move to .env before deploying

# Home page
@app.route("/")
def home():
    return render_template("index.html")

# Login page
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter both email and password.", "error")
            return render_template("login.html")

        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT user_id, name, email, password, role FROM users WHERE email = %s",
                (email,),
            )
            user = cursor.fetchone()

            if user and check_password_hash(user["password"], password):
                session["user_id"] = user["user_id"]
                session["name"] = user["name"]
                session["role"] = user["role"]

                if user["role"] == "donor":
                    return redirect(url_for("donor_dashboard"))
                elif user["role"] == "charity":
                    return redirect(url_for("charity_dashboard"))
                elif user["role"] == "admin":
                    return redirect(url_for("admin_dashboard"))
            else:
                flash("Invalid email or password.", "error")
        except mysql.connector.Error as err:
            flash(f"Database error: {err}", "error")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template("login.html")

# Logout
@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

# Registration page
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "").strip().lower()

        if not name or not email or not password:
            flash("All fields are required.", "error")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "error")
            return render_template("register.html")

        if role not in ("donor", "charity"):
            flash("Please choose a valid account type.", "error")
            return render_template("register.html")

        hashed_password = generate_password_hash(password)

        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO users (name, email, password, role)
                VALUES (%s, %s, %s, %s)
                """,
                (name, email, hashed_password, role),
            )
            conn.commit()
            flash("Account created successfully! You can now log in.", "success")
            return redirect(url_for("login"))
        except mysql.connector.IntegrityError:
            flash("An account with this email already exists.", "error")
        except mysql.connector.Error as err:
            flash(f"Database error: {err}", "error")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template("register.html")

# Donor dashboard (Modules 4, 5 & 9: My Donations + Incoming Requests)
@app.route("/donor")
def donor_dashboard():
    if session.get("role") != "donor":
        flash("Please log in as a donor to access this page.", "error")
        return redirect(url_for("login"))

    donations = []
    incoming_requests = []
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Fetch this donor's donations
        cursor.execute(
            """
            SELECT donation_id, food_name, category, quantity, pickup_location,
                   pickup_deadline, status
            FROM food_donations
            WHERE donor_id = %s
            ORDER BY donation_id DESC
            """,
            (session["user_id"],),
        )
        donations = cursor.fetchall()

        # Fetch incoming requests for this donor's donations
        cursor.execute(
            """
            SELECT r.request_id, r.donation_id, r.requested_quantity,
                   r.request_status, r.request_date,
                   d.food_name, d.quantity AS available_quantity,
                   u.name AS charity_name
            FROM donation_requests r
            JOIN food_donations d ON r.donation_id = d.donation_id
            JOIN users u ON r.charity_id = u.user_id
            WHERE d.donor_id = %s
            ORDER BY r.request_date DESC
            """,
            (session["user_id"],),
        )
        incoming_requests = cursor.fetchall()
    except mysql.connector.Error as err:
        flash(f"Database error: {err}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template(
        "donor_dashboard.html",
        donations=donations,
        incoming_requests=incoming_requests,
    )

# Approve or reject a donation request (Module 9)
@app.route("/handle_request/<int:request_id>/<action>", methods=["POST"])
def handle_request(request_id, action):
    if session.get("role") != "donor":
        flash("Please log in as a donor to manage requests.", "error")
        return redirect(url_for("login"))

    if action not in ("approve", "reject"):
        flash("Invalid action.", "error")
        return redirect(url_for("donor_dashboard"))

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Verify the request belongs to a donation owned by this donor
        cursor.execute(
            """
            SELECT r.request_id, r.donation_id, r.requested_quantity, r.request_status,
                   d.quantity AS available_quantity, d.donor_id
            FROM donation_requests r
            JOIN food_donations d ON r.donation_id = d.donation_id
            WHERE r.request_id = %s AND d.donor_id = %s
            """,
            (request_id, session["user_id"]),
        )
        req = cursor.fetchone()

        if not req:
            flash("Request not found.", "error")
            return redirect(url_for("donor_dashboard"))

        if req["request_status"] != "pending":
            flash("This request has already been processed.", "error")
            return redirect(url_for("donor_dashboard"))

        if action == "approve":
            if req["requested_quantity"] > req["available_quantity"]:
                flash("Not enough quantity remaining to approve this request.", "error")
                return redirect(url_for("donor_dashboard"))

            new_qty = req["available_quantity"] - req["requested_quantity"]
            new_status = "claimed" if new_qty == 0 else "available"

            cursor.execute(
                "UPDATE donation_requests SET request_status = 'approved' WHERE request_id = %s",
                (request_id,),
            )
            cursor.execute(
                "UPDATE food_donations SET quantity = %s, status = %s WHERE donation_id = %s",
                (new_qty, new_status, req["donation_id"]),
            )

            cursor.execute(
                "SELECT charity_id FROM donation_requests WHERE request_id = %s",
                (request_id,),
            )
            req_info = cursor.fetchone()
            if req_info:
                cursor.execute(
                    "INSERT INTO notifications (user_id, message) VALUES (%s, %s)",
                    (
                        req_info["charity_id"],
                        f"Your request #{request_id} for donation #{req['donation_id']} has been approved.",
                    ),
                )
            conn.commit()
            flash("Request approved and donation quantity updated!", "success")
        else:
            cursor.execute(
                "UPDATE donation_requests SET request_status = 'rejected' WHERE request_id = %s",
                (request_id,),
            )
            cursor.execute(
                "SELECT charity_id, donation_id FROM donation_requests WHERE request_id = %s",
                (request_id,),
            )
            req_info = cursor.fetchone()
            if req_info:
                cursor.execute(
                    "INSERT INTO notifications (user_id, message) VALUES (%s, %s)",
                    (
                        req_info["charity_id"],
                        f"Your request #{request_id} for donation #{req_info['donation_id']} has been rejected.",
                    ),
                )
            conn.commit()
            flash("Request rejected.", "success")

    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        flash(f"Database error: {err}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for("donor_dashboard"))

# Mark an approved donation request as collected (Module 10)
@app.route("/requests/<int:req_id>/collect", methods=["POST"])
def mark_request_collected(req_id):
    if session.get("role") != "donor":
        flash("Please log in as a donor to mark requests as collected.", "error")
        return redirect(url_for("login"))

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Verify the request belongs to a donation owned by this donor
        cursor.execute(
            """
            SELECT r.request_id, r.donation_id, r.charity_id, r.request_status,
                   d.food_name, d.donor_id
            FROM donation_requests r
            JOIN food_donations d ON r.donation_id = d.donation_id
            WHERE r.request_id = %s AND d.donor_id = %s
            """,
            (req_id, session["user_id"]),
        )
        req = cursor.fetchone()

        if not req:
            flash("Request not found.", "error")
            return redirect(url_for("donor_dashboard"))

        if req["request_status"] != "approved":
            flash("Only approved requests can be marked as collected.", "error")
            return redirect(url_for("donor_dashboard"))

        cursor.execute(
            """
            UPDATE donation_requests
            SET request_status = 'collected', collected_at = NOW()
            WHERE request_id = %s
            """,
            (req_id,),
        )
        cursor.execute(
            "INSERT INTO notifications (user_id, message) VALUES (%s, %s)",
            (
                req["charity_id"],
                f"Pickup confirmed as collected for: {req['food_name']} (request #{req_id}).",
            ),
        )
        conn.commit()
        flash("Donation marked as collected!", "success")
    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        flash(f"Database error: {err}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for("donor_dashboard"))

# Add food donation
@app.route("/add_food", methods=["GET", "POST"])
def add_food():
    if session.get("role") != "donor":
        flash("Please log in as a donor to add food.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":
        food_name = request.form.get("food_name", "").strip()
        category = request.form.get("category", "").strip()
        quantity_raw = request.form.get("quantity", "").strip()
        description = request.form.get("description", "").strip()
        pickup_location = request.form.get("pickup_location", "").strip()
        pickup_deadline = request.form.get("pickup_deadline", "").strip()
        storage_details = request.form.get("storage_details", "").strip()

        if not food_name or not quantity_raw or not pickup_location or not pickup_deadline:
            flash("Please fill in all required fields.", "error")
            return render_template("add_food.html")

        try:
            quantity = int(quantity_raw)
            if quantity <= 0:
                raise ValueError
        except ValueError:
            flash("Quantity must be a positive whole number.", "error")
            return render_template("add_food.html")

        # Convert HTML datetime-local ("YYYY-MM-DDTHH:MM") to MySQL DATETIME format
        pickup_deadline_mysql = pickup_deadline.replace("T", " ")

        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO food_donations
                (donor_id, food_name, category, quantity, description, pickup_location, pickup_deadline, storage_details, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'available')
                """,
                (
                    session["user_id"],
                    food_name,
                    category,
                    quantity,
                    description,
                    pickup_location,
                    pickup_deadline_mysql,
                    storage_details,
                ),
            )
            conn.commit()
            flash("Food donation added successfully!", "success")
            return redirect(url_for("donor_dashboard"))
        except mysql.connector.Error as err:
            flash(f"Database error: {err}", "error")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template("add_food.html")

# Charity dashboard (Modules 6, 7 & 8: Listings + Search/Filter + My Requests)
@app.route("/charity")
def charity_dashboard():
    if session.get("role") != "charity":
        flash("Please log in as a charity to access this page.", "error")
        return redirect(url_for("login"))

    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()

    query = """
        SELECT d.donation_id, d.food_name, d.category, d.quantity,
               d.description, d.pickup_location, d.pickup_deadline,
               d.storage_details, d.status, u.name AS donor_name
        FROM food_donations d
        JOIN users u ON d.donor_id = u.user_id
        WHERE d.status = 'available'
          AND d.pickup_deadline > NOW()
    """
    params = []

    if search:
        query += " AND (d.food_name LIKE %s OR d.pickup_location LIKE %s)"
        like_term = f"%{search}%"
        params.extend([like_term, like_term])

    if category:
        query += " AND d.category = %s"
        params.append(category)

    query += " ORDER BY d.pickup_deadline ASC"

    listings = []
    my_requests = []
    notifications = []
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params)
        listings = cursor.fetchall()

        cursor.execute(
            """
            SELECT r.request_id, r.requested_quantity, r.request_status, r.request_date,
                   d.food_name, d.pickup_location, d.pickup_deadline
            FROM donation_requests r
            JOIN food_donations d ON r.donation_id = d.donation_id
            WHERE r.charity_id = %s
            ORDER BY r.request_date DESC
            """,
            (session["user_id"],),
        )
        my_requests = cursor.fetchall()

        cursor.execute(
            """
            SELECT notification_id, message, is_read, created_at
            FROM notifications
            WHERE user_id = %s
            ORDER BY notification_id DESC
            LIMIT 20
            """,
            (session["user_id"],),
        )
        notifications = cursor.fetchall()
    except mysql.connector.Error as err:
        flash(f"Database error: {err}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template(
        "charity_dashboard.html",
        listings=listings,
        my_requests=my_requests,
        notifications=notifications,
        search=search,
        selected_category=category,
    )

# Submit a donation request (Module 8)
@app.route("/request_donation/<int:donation_id>", methods=["POST"])
def request_donation(donation_id):
    if session.get("role") != "charity":
        flash("Please log in as a charity to request donations.", "error")
        return redirect(url_for("login"))

    qty_raw = request.form.get("requested_quantity", "").strip()
    try:
        requested_quantity = int(qty_raw)
        if requested_quantity <= 0:
            raise ValueError
    except ValueError:
        flash("Requested quantity must be a positive whole number.", "error")
        return redirect(url_for("charity_dashboard"))

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT donation_id, quantity, status
            FROM food_donations
            WHERE donation_id = %s AND status = 'available' AND pickup_deadline > NOW()
            """,
            (donation_id,),
        )
        donation = cursor.fetchone()

        if not donation:
            flash("This donation is no longer available.", "error")
            return redirect(url_for("charity_dashboard"))

        if requested_quantity > donation["quantity"]:
            flash(
                f"You can request at most {donation['quantity']} for this donation.",
                "error",
            )
            return redirect(url_for("charity_dashboard"))

        cursor.execute(
            """
            INSERT INTO donation_requests (donation_id, charity_id, requested_quantity, request_status)
            VALUES (%s, %s, %s, 'pending')
            """,
            (donation_id, session["user_id"], requested_quantity),
        )
        conn.commit()
        flash("Donation request submitted successfully!", "success")
    except mysql.connector.Error as err:
        flash(f"Database error: {err}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for("charity_dashboard"))

# Admin dashboard (Modules 10 & 11: Overview, Users, Donations, Requests & Organizations)
@app.route("/admin")
def admin_dashboard():
    if session.get("role") != "admin":
        flash("Please log in as an admin to access this page.", "error")
        return redirect(url_for("login"))

    stats = {"users": 0, "donations": 0, "requests": 0, "pending": 0}
    users = []
    donations = []
    requests_list = []
    organizations = []
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS count FROM users")
        stats["users"] = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM food_donations")
        stats["donations"] = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM donation_requests")
        stats["requests"] = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM donation_requests WHERE request_status = 'pending'")
        stats["pending"] = cursor.fetchone()["count"]

        cursor.execute("SELECT user_id, name, email, role FROM users ORDER BY user_id DESC")
        users = cursor.fetchall()

        cursor.execute(
            """
            SELECT d.donation_id, d.food_name, d.category, d.quantity,
                   d.pickup_location, d.pickup_deadline, d.status,
                   u.name AS donor_name
            FROM food_donations d
            JOIN users u ON d.donor_id = u.user_id
            ORDER BY d.donation_id DESC
            """
        )
        donations = cursor.fetchall()

        cursor.execute(
            """
            SELECT r.request_id, r.requested_quantity, r.request_status, r.request_date,
                   d.food_name, u.name AS charity_name
            FROM donation_requests r
            JOIN food_donations d ON r.donation_id = d.donation_id
            JOIN users u ON r.charity_id = u.user_id
            ORDER BY r.request_date DESC
            """
        )
        requests_list = cursor.fetchall()

        cursor.execute(
            """
            SELECT o.organization_id, o.user_id, o.organization_name,
                   o.address, o.phone, o.verification_status, o.is_verified,
                   u.name AS owner_name, u.email AS owner_email
            FROM organizations o
            JOIN users u ON o.user_id = u.user_id
            ORDER BY o.organization_id DESC
            """
        )
        organizations = cursor.fetchall()
    except mysql.connector.Error as err:
        flash(f"Database error: {err}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template(
        "admin_dashboard.html",
        stats=stats,
        users=users,
        donations=donations,
        requests_list=requests_list,
        organizations=organizations,
    )

# Verify an organization (Module 11)
@app.route("/admin/organizations/<int:org_id>/verify", methods=["POST"])
def verify_organization(org_id):
    if session.get("role") != "admin":
        flash("Please log in as an admin to manage organizations.", "error")
        return redirect(url_for("login"))

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE organizations
            SET verification_status = 'verified', is_verified = 1
            WHERE organization_id = %s
            """,
            (org_id,),
        )
        conn.commit()
        flash("Organization verified!", "success")
    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        flash(f"Database error: {err}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for("admin_dashboard"))

# Reject an organization (Module 11 optional action)
@app.route("/admin/organizations/<int:org_id>/reject", methods=["POST"])
def reject_organization(org_id):
    if session.get("role") != "admin":
        flash("Please log in as an admin to manage organizations.", "error")
        return redirect(url_for("login"))

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE organizations
            SET verification_status = 'rejected', is_verified = 0
            WHERE organization_id = %s
            """,
            (org_id,),
        )
        conn.commit()
        flash("Organization rejected.", "success")
    except mysql.connector.Error as err:
        if conn:
            conn.rollback()
        flash(f"Database error: {err}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for("admin_dashboard"))

# Reports (Module 12: Donation statistics)
@app.route("/admin/reports")
def admin_reports():
    if session.get("role") != "admin":
        flash("Please log in as an admin to view reports.", "error")
        return redirect(url_for("login"))

    summary = {
        "total_donations": 0,
        "total_quantity": 0,
        "available_donations": 0,
        "claimed_donations": 0,
        "total_requests": 0,
        "pending_requests": 0,
        "approved_requests": 0,
        "collected_requests": 0,
        "rejected_requests": 0,
        "verified_orgs": 0,
    }
    by_category = []
    by_request_status = []
    top_donors = []

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_donations,
                COALESCE(SUM(quantity), 0) AS total_quantity,
                COALESCE(SUM(CASE WHEN status = 'available' THEN 1 ELSE 0 END), 0) AS available_donations,
                COALESCE(SUM(CASE WHEN status = 'claimed' THEN 1 ELSE 0 END), 0) AS claimed_donations
            FROM food_donations
            """
        )
        row = cursor.fetchone() or {}
        summary.update(row)

        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_requests,
                COALESCE(SUM(CASE WHEN request_status = 'pending' THEN 1 ELSE 0 END), 0) AS pending_requests,
                COALESCE(SUM(CASE WHEN request_status = 'approved' THEN 1 ELSE 0 END), 0) AS approved_requests,
                COALESCE(SUM(CASE WHEN request_status = 'collected' THEN 1 ELSE 0 END), 0) AS collected_requests,
                COALESCE(SUM(CASE WHEN request_status = 'rejected' THEN 1 ELSE 0 END), 0) AS rejected_requests
            FROM donation_requests
            """
        )
        row = cursor.fetchone() or {}
        summary.update(row)

        cursor.execute(
            """
            SELECT COUNT(*) AS verified_orgs
            FROM organizations
            WHERE verification_status = 'verified' OR is_verified = 1
            """
        )
        row = cursor.fetchone() or {}
        summary["verified_orgs"] = row.get("verified_orgs", 0)

        cursor.execute(
            """
            SELECT
                COALESCE(NULLIF(category, ''), 'Uncategorized') AS category,
                COUNT(*) AS donation_count,
                COALESCE(SUM(quantity), 0) AS total_quantity
            FROM food_donations
            GROUP BY COALESCE(NULLIF(category, ''), 'Uncategorized')
            ORDER BY total_quantity DESC, donation_count DESC
            """
        )
        by_category = cursor.fetchall()

        cursor.execute(
            """
            SELECT
                request_status,
                COUNT(*) AS count,
                COALESCE(SUM(requested_quantity), 0) AS total_requested_qty
            FROM donation_requests
            GROUP BY request_status
            ORDER BY count DESC
            """
        )
        by_request_status = cursor.fetchall()

        cursor.execute(
            """
            SELECT
                u.user_id,
                u.name AS donor_name,
                u.email,
                COUNT(d.donation_id) AS donation_count,
                COALESCE(SUM(d.quantity), 0) AS total_quantity
            FROM users u
            JOIN food_donations d ON d.donor_id = u.user_id
            GROUP BY u.user_id, u.name, u.email
            ORDER BY total_quantity DESC, donation_count DESC
            LIMIT 10
            """
        )
        top_donors = cursor.fetchall()
    except mysql.connector.Error as err:
        flash(f"Database error: {err}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template(
        "admin_reports.html",
        summary=summary,
        by_category=by_category,
        by_request_status=by_request_status,
        top_donors=top_donors,
    )

@app.route("/admin/reports/export.csv")
def export_reports_csv():
    if session.get("role") != "admin":
        flash("Please log in as an admin to export reports.", "error")
        return redirect(url_for("login"))

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "donation_id", "food_name", "category", "quantity",
        "pickup_location", "pickup_deadline", "status", "donor_name"
    ])

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT d.donation_id, d.food_name, d.category, d.quantity,
                   d.pickup_location, d.pickup_deadline, d.status,
                   u.name AS donor_name
            FROM food_donations d
            JOIN users u ON d.donor_id = u.user_id
            ORDER BY d.donation_id DESC
            """
        )
        for r in cursor.fetchall():
            writer.writerow([
                r["donation_id"], r["food_name"], r["category"], r["quantity"],
                r["pickup_location"], r["pickup_deadline"], r["status"], r["donor_name"]
            ])
    except mysql.connector.Error as err:
        flash(f"Database error: {err}", "error")
        return redirect(url_for("admin_reports"))
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=foodrescue_donations_report.csv"},
    )

if __name__ == "__main__":
    app.run(debug=True)