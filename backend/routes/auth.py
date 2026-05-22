from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from backend.database.base import Session
from backend.database.user import User
from sqlalchemy import func

auth_bp = Blueprint('auth', __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email").strip().lower()
        password = request.form.get("password")

        db_session = Session()
        try:
            user = db_session.query(User).filter(func.lower(User.Email) == email).first()

            if user and user.Password == password:
                session.clear()
                session['user_id'] = user.UserID
                session['user_name'] = f"{user.FirstName} {user.LastName}"
                session['is_global_staff'] = 1 if user.IsGlobalStaff == 1 else 0
                return redirect(url_for('home.home_page'))

            flash("Invalid credentials", "error")
        finally:
            db_session.close()

    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        db_session = Session()
        try:
            new_user = User(
                FirstName=request.form.get("first_name"),
                LastName=request.form.get("last_name"),
                Email=request.form.get("email").strip().lower(),
                Password=request.form.get("password"),
                Program=request.form.get("program"),
                Department=request.form.get("department"),
                IsGlobalStaff=0
            )

            db_session.add(new_user)
            db_session.commit()

            flash("Registration successful!", "success")
            return redirect(url_for("auth.login"))

        except Exception as e:
            db_session.rollback()
            flash(f"Registration failed: {e}", "error")

        finally:
            db_session.close()

    return render_template("register.html")


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email").strip().lower()
        first_name = request.form.get("first_name").strip()
        last_name = request.form.get("last_name").strip()
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_password")

        if new_password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("auth.forgot_password"))

        db_session = Session()
        try:
            user = db_session.query(User).filter(
                func.lower(User.Email) == email,
                func.lower(User.FirstName) == first_name.lower(),
                func.lower(User.LastName) == last_name.lower()
            ).first()

            if not user:
                flash("Account information does not match our records.", "error")
                return redirect(url_for("auth.forgot_password"))

            user.Password = new_password
            db_session.commit()

            flash("Password updated successfully. You may now log in.", "success")
            return redirect(url_for("auth.login"))

        except Exception as e:
            db_session.rollback()
            flash(f"Password reset failed: {e}", "error")

        finally:
            db_session.close()

    return render_template("forgot_password.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for('auth.login'))