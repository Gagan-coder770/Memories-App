from flask import Flask, render_template
from config import Config
from routes.user_routes import user_bp
from routes.post_routes import post_bp
from routes.analytics_routes import analytics_bp

app = Flask(__name__)
app.config.from_object(Config)

# Register blueprints (modules)
app.register_blueprint(user_bp, url_prefix="/user")
app.register_blueprint(post_bp, url_prefix="/posts")
app.register_blueprint(analytics_bp, url_prefix="/analytics")

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
