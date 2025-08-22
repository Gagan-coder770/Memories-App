from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from db import users_collection
from bson.objectid import ObjectId
import os
from werkzeug.utils import secure_filename
from config import Config
from models.user_model import UserModel   # <-- ADD THIS

user_bp = Blueprint("user", __name__, url_prefix="/user")

# --- Profile ---
@user_bp.route("/profile", methods=["GET", "POST"])
def profile():
    if "username" not in session:
        flash("Please log in to access your profile.", "warning")
        return redirect(url_for("user.login"))

    user = users_collection.find_one({"username": session["username"]})

    if request.method == "POST":
        username = request.form.get("username")
        bio = request.form.get("bio")
        profile_pic = request.files.get("profile_pic")

        update_data = {"username": username, "bio": bio}

        # Handle profile pic upload
        if profile_pic and profile_pic.filename:
            filename = secure_filename(profile_pic.filename)
            save_path = os.path.join(Config.UPLOAD_FOLDER, filename)
            profile_pic.save(save_path)
            update_data["profile_pic"] = f"uploads/{filename}"

        users_collection.update_one({"_id": user["_id"]}, {"$set": update_data})

        # Update session username too
        session["username"] = username

        flash("Profile updated successfully!", "success")
        return redirect(url_for("user.profile"))

    return render_template("profile.html", user=user)


# --- Register ---
@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "").strip()

        # Validate inputs
        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        username = username.lower()

        # Check if username already exists
        if UserModel.find_by_username(username):
            flash("Username already taken. Please choose another one.", "warning")
            return render_template("register.html")

        try:
            UserModel.create(username, email, password)
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("user.login"))
        except Exception as e:
            flash(f"Registration failed: {e}", "danger")

    return render_template("register.html")


# --- Login ---
@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "").strip()

        user = UserModel.find_by_username(username)
        if user and UserModel.verify_password(user, password):
            session["username"] = user["username"]
            flash("Logged in successfully.", "success")
            return redirect(url_for("index"))
        flash("Invalid credentials", "danger")
    return render_template("login.html")


# --- Logout ---
@user_bp.route("/logout")
def logout():
    session.pop("username", None)
    flash("Logged out.", "info")
    return redirect(url_for("index"))
