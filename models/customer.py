from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()
client = MongoClient(os.getenv('MONGO_URI'))
db = client.get_database()
print("Database Name:", db.name)
class Customer:
    print("Collections:", db.list_collection_names())
    collection = db.customers

    @staticmethod
    def create_customer(data):
        print(data)
        return Customer.collection.insert_one(data)

    @staticmethod
    def get_all_customers():
        return list(Customer.collection.find())

    @staticmethod
    def get_customer_by_id(id):
        return Customer.collection.find_one({'_id': id})

    @staticmethod
    def update_customer(id, data):
        return Customer.collection.update_one({'_id': id}, {'$set': data})

    @staticmethod
    def delete_customer(id):
        return Customer.collection.delete_one({'_id': id})