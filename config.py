import os
from dotenv import load_dotenv


load_dotenv()


class Config:
	SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
	MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
	DB_NAME = os.getenv("DB_NAME", "memories_db")
	UPLOAD_FOLDER = os.path.join("static", "uploads")
	MAX_CONTENT_LENGTH = MAX_CONTENT_LENGTH = 500 * 1024 * 1024 # Set max upload size (example: 500 MB)

	ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "mp4", "mov", "avi", "webm" , "3gp"}