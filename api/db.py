import os
import pymongo
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv('MONGODB_URI')
MONGODB_NAME = os.getenv('MONGODB_NAME', 'pharmacy_db')

client = pymongo.MongoClient(MONGODB_URI)
db = client[MONGODB_NAME]

users_collection = db['users']
categories_collection = db['categories']
medicines_collection = db['medicines']
cart_collection = db['cart']
orders_collection = db['orders']

users_collection.create_index('email', unique=True)
categories_collection.create_index('categoryName', unique=True)
medicines_collection.create_index('medicineName')
medicines_collection.create_index('category')
orders_collection.create_index('userId')
cart_collection.create_index('userId')
