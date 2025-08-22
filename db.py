from pymongo import MongoClient
from config import Config

# connect to Mongo
client = MongoClient(Config.MONGO_URI)

# main database
db = client[Config.DB_NAME]

# collections
users_collection = db["users"]
posts_collection = db["posts"]
