
from flask import Flask, render_template, request, redirect, url_for, flash, session
from database import connect_db
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = "queueless_secret_key"


# =====================================
# HOME PAGE
# =====================================

@app.route("/")
def home():
    return render_template("index.html")


# =====================================
# REGISTRATION PAGE
# =====================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form["full_name"]
        email = request.form["email"]
        phone = request.form["phone"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            flash("Passwords do not match!")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        db = connect_db()
        cursor = db.cursor()

        try:
            cursor.execute("""
                INSERT INTO users
                (full_name, email, phone, password)
                VALUES (?, ?, ?, ?)
            """, (full_name, email, phone, hashed_password))

            db.commit()

            flash("Registration successful! Please login.")
            return redirect(url_for("login"))

        except Exception as e:
            print("DATABASE ERROR:", e)
            flash("This email is already registered!")

        finally:
            db.close()

    return render_template("register.html")


# =====================================
# USER LOGIN PAGE
# =====================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        db = connect_db()
        cursor = db.cursor()

        cursor.execute("""
            SELECT * FROM users
            WHERE email = ?
        """, (email,))

        user = cursor.fetchone()
        db.close()

        if user and check_password_hash(user[4], password):

            session.clear()
            session["user_id"] = user[0]
            session["user_name"] = user[1]

            flash("Login successful!")

            return redirect(url_for("dashboard"))

        else:
            flash("Invalid email or password!")
            return redirect(url_for("login"))

    return render_template("login.html")


# =====================================
# ADMIN LOGIN PAGE
# =====================================

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        db = connect_db()
        cursor = db.cursor()

        cursor.execute("""
            SELECT * FROM admins
            WHERE email = ?
        """, (email,))

        admin_account = cursor.fetchone()
        db.close()

        if admin_account and check_password_hash(admin_account[3], password):

            session.clear()
            session["admin_id"] = admin_account[0]
            session["admin_name"] = admin_account[1]

            flash("Admin login successful!")

            return redirect(url_for("admin"))

        else:
            flash("Invalid Admin Email or Password!")
            return redirect(url_for("admin_login"))

    return render_template("admin_login.html")


# =====================================
# USER DASHBOARD
# =====================================

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        user_name=session["user_name"],
        token_number=None,
        queue_position=None,
        token_status=None
    )


# =====================================
# TOKEN BOOKING PAGE
# =====================================

@app.route("/booking", methods=["GET", "POST"])
def booking():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        service_name = request.form.get("service")

        if not service_name:
            flash("Please select a service!")
            return redirect(url_for("booking"))

        db = connect_db()
        cursor = db.cursor()

        try:
            cursor.execute("""
                SELECT service_id
                FROM services
                WHERE service_name = ?
            """, (service_name,))

            service = cursor.fetchone()

            if service is None:
                flash("Selected service is not available!")
                return redirect(url_for("booking"))

            service_id = service[0]

            cursor.execute("""
                SELECT COALESCE(MAX(token_id), 0) + 1
                FROM tokens
            """)

            next_token_id = cursor.fetchone()[0]
            token_number = f"B-{next_token_id:03d}"

            cursor.execute("""
                INSERT INTO tokens
                (user_id, service_id, token_number, status)
                VALUES (?, ?, ?, ?)
            """, (
                session["user_id"],
                service_id,
                token_number,
                "Waiting"
            ))

            db.commit()

            flash(f"Your token {token_number} has been generated!")

            return redirect(url_for("tracking"))

        except Exception as e:
            db.rollback()
            print("TOKEN BOOKING ERROR:", e)
            flash("Unable to generate token. Please try again.")

        finally:
            db.close()

    return render_template(
        "booking.html",
        user_name=session["user_name"]
    )


# =====================================
# QUEUE TRACKING PAGE
# =====================================

@app.route("/tracking")
def tracking():

    if "user_id" not in session:
        return redirect(url_for("login"))

    db = connect_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT
            t.token_id,
            t.token_number,
            t.status,
            s.service_name
        FROM tokens t
        JOIN services s
        ON t.service_id = s.service_id
        WHERE t.user_id = ?
        ORDER BY t.token_id DESC
        LIMIT 1
    """, (session["user_id"],))

    token = cursor.fetchone()

    queue_position = None
    token_number = None
    token_status = None
    service_name = None

    if token:

        token_id = token[0]
        token_number = token[1]
        token_status = token[2]
        service_name = token[3]

        if token_status.lower() == "waiting":

            cursor.execute("""
                SELECT COUNT(*)
                FROM tokens
                WHERE status = 'Waiting'
                AND token_id <= ?
            """, (token_id,))

            queue_position = cursor.fetchone()[0]

        else:
            queue_position = "—"

    db.close()

    return render_template(
        "tracking.html",
        user_name=session["user_name"],
        token_number=token_number,
        service_name=service_name,
        queue_position=queue_position,
        token_status=token_status
    )


# =====================================
# ADMIN PANEL
# =====================================

@app.route("/admin")
def admin():

    # Admin Authentication
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    db = connect_db()
    cursor = db.cursor()

    # Total Registered Customers
    cursor.execute("""
        SELECT COUNT(*)
        FROM users
    """)

    total_customers = cursor.fetchone()[0]

    # Total Waiting Tokens
    cursor.execute("""
        SELECT COUNT(*)
        FROM tokens
        WHERE status = 'Waiting'
    """)

    in_queue = cursor.fetchone()[0]

    # Total Completed Tokens
    cursor.execute("""
        SELECT COUNT(*)
        FROM tokens
        WHERE status = 'Completed'
    """)

    completed = cursor.fetchone()[0]

    # Latest 5 Tokens
    cursor.execute("""
        SELECT
            t.token_number,
            s.service_name,
            t.status
        FROM tokens t
        JOIN services s
        ON t.service_id = s.service_id
        ORDER BY t.token_id DESC
        LIMIT 5
    """)

    recent_tokens = cursor.fetchall()

    db.close()

    return render_template(
        "admin.html",
        total_customers=total_customers,
        in_queue=in_queue,
        completed=completed,
        recent_tokens=recent_tokens,
        admin_name=session["admin_name"]
    )


# =====================================
# ADMIN LOGOUT
# =====================================

@app.route("/admin-logout")
def admin_logout():

    session.clear()

    flash("Admin logged out successfully!")

    return redirect(url_for("admin_login"))


# =====================================
# USER LOGOUT
# =====================================

@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out!")

    return redirect(url_for("login"))


# =====================================
# RUN APPLICATION
# =====================================

if __name__ == "__main__":
    app.run(debug=True)
