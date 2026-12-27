from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.services.auth_service import AuthService

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("uid"):
        return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        user = AuthService.authenticate(email, password)
        if user:
            session.clear()
            session["uid"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            session.permanent = True
            import jwt, time
            from flask import current_app
            session["jwt"] = jwt.encode({"sub": str(user["id"]), "role": user["role"], "exp": int(time.time())+28800}, current_app.secret_key, algorithm="HS256")
            return redirect(url_for("dashboard.index"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")

@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been signed out.", "success")
    return redirect(url_for("auth.login"))
