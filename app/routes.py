from flask import render_template, redirect, url_for, flash, request
from flask_login import current_user, login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
import sqlalchemy as sa
from app import app, db
from app.models import User
from flask import jsonify
from app.queries import get_all_franchises, pick_random_person, update_user_hist_table


@app.route('/', methods=['GET', 'POST'])
@app.route('/index', methods=['GET', 'POST'])
def index():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    if request.method == 'POST':
        username_input = (request.form.get("username") or "").strip()
        password_input = request.form.get("password") or ""

        row = db.session.execute(
            sa.text(
                "SELECT userId, username, password "
                "FROM users "
                "WHERE username = :username"
            ),
            {"username": username_input},
        ).mappings().first()

        if (
            row is None
            or not row["password"]
            or not check_password_hash(row["password"], password_input)
        ):
            flash("Invalid username or password.")
            return redirect(url_for("index"))

        user = User(userId=row["userId"], username=row["username"])
        login_user(user)

        next_page = request.args.get("next")
        if not next_page or not next_page.startswith("/"):
            next_page = url_for("home")
        return redirect(next_page)

    return render_template("login.html", title="Sign In")


@app.route('/home')
@login_required
def home():
    return render_template('home.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home'))

    if request.method == 'POST':
        username_input = (request.form.get("username") or "").strip()
        password_input = request.form.get("password") or ""

        if not username_input or not password_input:
            flash("Please enter both a username and a password.")
            return redirect(url_for("register"))

        existing = db.session.execute(
            sa.text("SELECT userId FROM users WHERE username = :username"),
            {"username": username_input},
        ).mappings().first()

        if existing is not None:
            flash("That username is already taken. Try another.")
            return redirect(url_for("register"))

        hashed_pw = generate_password_hash(password_input)
        db.session.execute(
            sa.text(
                "INSERT INTO users (username, password) "
                "VALUES (:username, :password)"
            ),
            {"username": username_input, "password": hashed_pw},
        )
        db.session.commit()

        flash("Account created! You can log in now.")
        return redirect(url_for("index"))

    return render_template("register.html", title="Register")

# For button for franchise selection
@app.route("/api/franchises")
@login_required
def api_franchises():
    return jsonify(get_all_franchises())

# For picking a random person from a franchise (HOME PAGE)
@app.route("/api/random-person/<franch_id>")
@login_required
def api_random_person(franch_id):
    update_user_hist_table(int(current_user.get_id()), franch_id)
    person = pick_random_person(franch_id)
    if not person:
        return jsonify({"error": "No qualifying player or manager found."}), 404
    return jsonify(person)

# For updating user history for a franchise (HOME PAGE)
@app.route("/api/update-user-hist/<franch_id>")
@login_required
def api_update_user_hist(franch_id):
    update_user_hist_table(int(current_user.get_id()), franch_id)
    return jsonify({"message": "User history updated successfully."})
