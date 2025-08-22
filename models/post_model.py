from db import db
from bson.objectid import ObjectId

class PostModel:
    collection = db["posts"]

    @staticmethod
    def create(username, title, description, image_path=None):
        post = {
            "username": username,
            "title": title,
            "description": description,
            "image": image_path,
            "likes": [],
        }
        PostModel.collection.insert_one(post)
        return post

    @staticmethod
    def feed():
        return list(PostModel.collection.find())

    @staticmethod
    def find(post_id):
        try:
            return PostModel.collection.find_one({"_id": ObjectId(post_id)})
        except:
            return None

    @staticmethod
    def toggle_like(post_id, username):
        post = PostModel.find(post_id)
        if not post:
            return None

        if username in post["likes"]:
            PostModel.collection.update_one(
                {"_id": ObjectId(post_id)},
                {"$pull": {"likes": username}}
            )
        else:
            PostModel.collection.update_one(
                {"_id": ObjectId(post_id)},
                {"$addToSet": {"likes": username}}
            )

        updated = PostModel.find(post_id)
        return len(updated["likes"]) if updated else 0
