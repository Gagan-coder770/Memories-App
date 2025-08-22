from flask import Blueprint, render_template, session, flash, redirect, url_for
from db import db

analytics_bp = Blueprint("analytics", __name__)

@analytics_bp.route("/analytics")
def analytics():
    # (Optional) require login / admin check
    if "username" not in session:
        flash("Please log in to view analytics.", "warning")
        return redirect(url_for("user.login"))

    # MongoDB queries
    user_count = db.users.count_documents({})
    post_count = db.posts.count_documents({})

    # Example: top 5 most liked posts
    top_posts = db.posts.find().sort("likes_count", -1).limit(5)

    return render_template("analytics.html",
                           user_count=user_count,
                           post_count=post_count,
                           top_posts=list(top_posts))
