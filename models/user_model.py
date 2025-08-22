from db import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime


users = db.users


class UserModel:
    @staticmethod
    def create(username: str, email: str, password: str):
        doc = {
            "username": username.lower().strip(),
            "email": email.lower().strip(),
            "password_hash": generate_password_hash(password),
            "bio": "",
            "created_at": datetime.utcnow(),
        }
        res = users.insert_one(doc)
        return str(res.inserted_id)

    @staticmethod
    def find_by_username(username: str):
        return users.find_one({"username": username.lower().strip()})

    @staticmethod
    def verify_password(user_doc, password: str) -> bool:
        return check_password_hash(user_doc.get("password_hash", ""), password)

    @staticmethod
    def update_profile(username: str, **fields):
        users.update_one({"username": username.lower().strip()}, {"$set": fields})