from flask import abort, render_template, redirect, url_for, flash, request
from flask_login import current_user, login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
import sqlalchemy as sa
from app import app, db
from app.models import User
from flask import jsonify
from app.queries import get_all_franchises, pick_random_person, pick_random_player, update_user_hist_table
from app.queries import build_player_report, manager_report, hall_of_fame, list_positions
from app.queries import cheat_players, list_players, managers, franchise_history

@app.route('/', methods=['GET', 'POST'])
@app.route('/index', methods=['GET', 'POST'])
def index():
    # redirects authenticated users to the home page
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

        # checks if the retrieved row is valid and if the password matches the hashed one in the DB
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
    selected_franch_id = request.args.get("franch_id")
    franchises = get_all_franchises()
    valid_franchise_ids = {franchise["franchID"] for franchise in franchises}
    if selected_franch_id not in valid_franchise_ids:
        selected_franch_id = None
    # saves old franchise selection to be used when returning to the home page
    return render_template(
        'home.html',
        selected_franch_id=selected_franch_id,
    )

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))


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

        # hash the password before storing it in the database
        hashed_pw = generate_password_hash(password_input)

        # insert the new user into the database with the hashed password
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

# For picking a random person from a franchise  
@app.route("/api/random-person/<franch_id>")
@login_required
def api_random_person(franch_id):
    person = pick_random_person(franch_id)
    if not person:
        return jsonify({"error": "No qualifying player or manager found."}), 404
    return jsonify(person)

# For picking a random player from a franchise (used by franchise history)
@app.route("/api/random-player/<franch_id>")
@login_required
def api_random_player(franch_id):
    player = pick_random_player(franch_id)
    if not player:
        return jsonify({"error": "No qualifying player found."}), 404
    return jsonify(player)

# For updating user history for a franchise 
@app.route("/api/update-user-hist/<franch_id>", methods=["POST"])
@login_required
def api_update_user_hist(franch_id):
    franchise = db.session.execute(
        sa.text("SELECT 1 FROM franchises WHERE franchID = :franch_id"),
        {"franch_id": franch_id},
    ).first()
    if not franchise:
        return jsonify({"error": "Unknown franchise."}), 404
    update_user_hist_table(int(current_user.get_id()), franch_id)
    return jsonify({"message": "User history updated successfully."})

@app.route("/api/positions/<player_id>/<franch_id>")
@login_required
def api_positions(player_id, franch_id):
    positions = list_positions(player_id, franch_id)
    return jsonify({"positions": positions})

@app.route("/api/hall-of-fame/<player_id>")
@login_required
def api_hall_of_fame(player_id):
    details = hall_of_fame(player_id)
    is_inducted = any(row["inducted"] == "Y" for row in details) # additional check for Hall of Fame status
    return jsonify({"is_hall_of_fame": is_inducted, "details": details})

@app.route("/player/<player_id>/<franch_id>")
@login_required
def player_report(player_id, franch_id):
    report = build_player_report(player_id, franch_id)
    if not report:
        abort(404)
    # render the player report template with the retrieved report and player information
    return render_template("playerReport.html", 
        report=report, 
        player={"nameFirst": report["nameFirst"], "nameLast": report["nameLast"]})

@app.route("/manager/<player_id>/<franch_id>")
@login_required
def manager_report_route(player_id, franch_id):
    report = manager_report(player_id, franch_id)
    if not report:
        abort(404)
    # render the manager report template with the retrieved report and manager information
    return render_template("managerReport.html", 
        report=report, 
        manager={"nameFirst": report["nameFirst"], "nameLast": report["nameLast"]})

# API routes for the various required buttons 

@app.route("/api/cheat-players/<franch_id>")
@login_required
def api_cheat_players(franch_id):
    players = cheat_players(franch_id)
    return jsonify({"players": players})

@app.route("/api/list-players/<franch_id>")
@login_required
def api_list_players(franch_id):
    players = list_players(franch_id)
    return jsonify({"players": players})

@app.route("/api/managers/<franch_id>")
@login_required
def api_managers(franch_id):
    managers_list = managers(franch_id)
    return jsonify({"managers": managers_list})

@app.route("/api/franchise-history")
@login_required
def api_franchise_history():
    user_id = int(current_user.get_id())
    history = franchise_history(user_id)
    return jsonify({"history": history})
