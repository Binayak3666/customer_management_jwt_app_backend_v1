from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import os

load_dotenv()
client = MongoClient(os.getenv('MONGO_URI'))
db = client.get_database()
print("Database Name:", db.name)

class User:
    print("Collections:", db.list_collection_names())
    collection = db.users

    @staticmethod
    def create_user(username, password, role='user'):
        hashed_password = generate_password_hash(password)
        user = {'username': username, 'password': hashed_password, 'role': role}
        return User.collection.insert_one(user)

    @staticmethod
    def find_user_by_username(username):
        return User.collection.find_one({'username': username})