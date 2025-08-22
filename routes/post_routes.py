from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models.post_model import PostModel
from config import Config
import os
from werkzeug.utils import secure_filename
from bson.objectid import ObjectId
from db import posts_collection


# Use the "posts" collection directly from db
# posts_collection is already imported from db

post_bp = Blueprint("post", __name__, url_prefix="/posts")


def _allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in Config.ALLOWED_EXTENSIONS



@post_bp.route("/feed")
def feed():
    all_posts = PostModel.feed()
    return render_template("feed.html", posts=all_posts)


@post_bp.route("/create", methods=["GET", "POST"])
def create_post():
    if "username" not in session:
        flash("Please log in to create a memory.", "warning")
        return redirect(url_for("user.login"))

    if request.method == "POST":
        title = request.form.get("title", "")
        description = request.form.get("description", "")
        image = request.files.get("image")

        image_path = None
        if image and image.filename:
            if not _allowed_file(image.filename):
                flash("Invalid image type.", "danger")
                return render_template("create_post.html")
            filename = secure_filename(image.filename)
            save_path = os.path.join(Config.UPLOAD_FOLDER, filename)
            # Avoid overwrite by appending a counter if needed
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(save_path):
                filename = f"{base}_{counter}{ext}"
                save_path = os.path.join(Config.UPLOAD_FOLDER, filename)
                counter += 1
            image.save(save_path)
            image_path = f"static/uploads/{filename}"


        PostModel.create(session["username"], title, description, image_path)
        flash("Memory posted!", "success")
        return redirect(url_for("post.feed"))

    return render_template("create_post.html")


@post_bp.route("/<post_id>")
def post_detail(post_id):
    p = PostModel.find(post_id)
    if not p:
        flash("Post not found", "warning")
        return redirect(url_for("post.feed"))
    return render_template("post_detail.html", post=p)


@post_bp.route("/<post_id>/like", methods=["POST"])
def like_toggle(post_id):
    if "username" not in session:
        flash("Log in to like posts.", "warning")
        return redirect(url_for("user.login"))
    new_count = PostModel.toggle_like(post_id, session["username"])
    if new_count is None:
        flash("Post not found.", "danger")
    return redirect(url_for("post.post_detail", post_id=post_id))


# --- Edit Post ---
@post_bp.route("/edit/<post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    post = posts_collection.find_one({"_id": ObjectId(post_id)})

    if not post or post["username"] != session.get("username"):
        flash("You are not allowed to edit this post!", "danger")
        return redirect(url_for("post.post_detail", post_id=post_id))

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]

        posts_collection.update_one(
            {"_id": ObjectId(post_id)},
            {"$set": {"title": title, "description": description}}
        )
        flash("Post updated successfully!", "success")
        return redirect(url_for("post.post_detail", post_id=post_id))

    return render_template("edit_post.html", post=post)


# --- Delete Post ---
@post_bp.route("/delete/<post_id>", methods=["POST"])
def delete_post(post_id):
    post = posts_collection.find_one({"_id": ObjectId(post_id)})

    if not post or post["username"] != session.get("username"):
        flash("You are not allowed to delete this post!", "danger")
        return redirect(url_for("post.post_detail", post_id=post_id))

    posts_collection.delete_one({"_id": ObjectId(post_id)})
    flash("Post deleted successfully!", "success")
    return redirect(url_for("post.feed"))
