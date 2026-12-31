
import re
import secrets

from functools import wraps

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify,
    current_app,
    abort
)

from database.db import (
    create_user,
    authenticate_user,
    get_user_by_id
)


auth = Blueprint("auth", __name__)


# CSRF token generation

def csrf_token():

    if "csrf_token" not in session:

        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


# CSRF token verification

def validate_csrf():

    expected = session.get("csrf_token", "")

    received = (
        request.form.get("csrf_token")
        or request.headers.get("X-CSRF-Token", "")
    )

    if not expected or not secrets.compare_digest(
        expected, received
    ):

        abort(400, description="Invalid security token.")


# Protect authenticated pages

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        user_id = session.get("user_id")

        if not user_id or not get_user_by_id(user_id):

            session.clear()

            if request.is_json:

                return jsonify({
                    "error": "Please sign in first."
                }), 401

            return redirect(url_for("auth.login"))

        return function(*args, **kwargs)

    return wrapper


# User registration

@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        validate_csrf()

        name = request.form.get("name", "").strip()

        email = request.form.get("email", "").strip().lower()

        password = request.form.get("password", "")

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        if not name or len(name) > 100:

            flash("Please enter a valid name.", "error")

        elif len(email) > 254 or not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", email
        ):

            flash("Please enter a valid email.", "error")

        elif not 8 <= len(password) <= 128:

            flash(
                "Password must contain 8 to 128 characters.",
                "error"
            )

        elif password != confirm_password:

            flash("Passwords do not match.", "error")

        elif create_user(name, email, password):

            flash(
                "Account created successfully. Please sign in.",
                "success"
            )

            return redirect(url_for("auth.login"))

        else:

            flash(
                "Unable to register. Email may already exist.",
                "error"
            )

    return render_template(
        "register.html",
        csrf_token=csrf_token()
    )


# User login

@auth.route("/login", methods=["GET", "POST"])
def login():

    if session.get("user_id"):

        if get_user_by_id(session["user_id"]):

            return redirect(url_for("home"))

        session.clear()

    if request.method == "POST":

        validate_csrf()

        email = request.form.get("email", "").strip().lower()

        password = request.form.get("password", "")

        user = None

        if len(email) <= 254 and len(password) <= 128:

            user = authenticate_user(email, password)

        if user:

            session.clear()

            session["user_id"] = user["id"]

            session["user_name"] = user["name"]

            session["user_email"] = user["email"]

            session["login_id"] = secrets.token_hex(32)

            session.permanent = False

            csrf_token()

            return redirect(url_for("home"))

        flash("Invalid email or password.", "error")

    return render_template(
        "login.html",
        csrf_token=csrf_token()
    )


# User logout

@auth.route("/logout", methods=["POST"])
@login_required
def logout():

    validate_csrf()

    cleanup = current_app.extensions.get(
        "document_cleanup"
    )

    if cleanup:

        cleanup(session.get("login_id"))

    session.clear()

    return redirect(url_for("auth.login"))
