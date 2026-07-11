import os
import sys
import django
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pharmacy.settings')
django.setup()

from api.db import users_collection, categories_collection, medicines_collection, orders_collection
from api.utils import hash_password


def seed():
    print("Seeding database...")

    users_collection.drop()
    categories_collection.drop()
    medicines_collection.drop()
    orders_collection.drop()

    users = [
        {
            'name': 'Admin',
            'email': 'admin@pharmacy.com',
            'phone': '9999999999',
            'address': 'Admin Office, Pharmacy HQ',
            'password': hash_password('admin123'),
            'role': 'admin',
            'isBlocked': False,
            'createdAt': datetime.utcnow()
        },
        {
            'name': 'Rahul Sharma',
            'email': 'rahul@gmail.com',
            'phone': '8888888888',
            'address': '123 MG Road, Mumbai, Maharashtra',
            'password': hash_password('rahul123'),
            'role': 'customer',
            'isBlocked': False,
            'createdAt': datetime.utcnow()
        },
        {
            'name': 'Priya Verma',
            'email': 'priya@gmail.com',
            'phone': '7777777777',
            'address': '456 Park Street, Delhi',
            'password': hash_password('priya123'),
            'role': 'customer',
            'isBlocked': False,
            'createdAt': datetime.utcnow()
        }
    ]
    users_result = users_collection.insert_many(users)
    print(f"Inserted {len(users_result.inserted_ids)} users")

    categories = [
        {'categoryName': 'Pain Relief', 'description': 'Medicines for pain and inflammation'},
        {'categoryName': 'Diabetes', 'description': 'Medicines for diabetes management'},
        {'categoryName': 'Vitamin Supplements', 'description': 'Vitamins and nutritional supplements'},
        {'categoryName': 'Skin Care', 'description': 'Skin care products and medicines'},
        {'categoryName': 'Baby Care', 'description': 'Products for baby care'},
        {'categoryName': 'Allergy', 'description': 'Anti-allergy medications'},
    ]
    cat_result = categories_collection.insert_many(categories)
    print(f"Inserted {len(cat_result.inserted_ids)} categories")

    medicines = [
        {
            'medicineName': 'Paracetamol 650',
            'brand': 'Cipla',
            'category': 'Pain Relief',
            'price': 45,
            'stock': 120,
            'description': 'Paracetamol 650mg tablets for relief of fever and mild to moderate pain.',
            'image': '',
            'expiryDate': '2027-12-31',
            'manufacturer': 'Cipla Ltd',
            'createdAt': datetime.utcnow()
        },
        {
            'medicineName': 'Dolo 650',
            'brand': 'Micro Labs',
            'category': 'Pain Relief',
            'price': 38,
            'stock': 90,
            'description': 'Dolo 650 contains Paracetamol 650mg. Used for fever and body ache.',
            'image': '',
            'expiryDate': '2027-06-30',
            'manufacturer': 'Micro Labs Ltd',
            'createdAt': datetime.utcnow()
        },
        {
            'medicineName': 'Metformin 500',
            'brand': 'Sun Pharma',
            'category': 'Diabetes',
            'price': 80,
            'stock': 65,
            'description': 'Metformin Hydrochloride 500mg for type 2 diabetes management.',
            'image': '',
            'expiryDate': '2027-09-30',
            'manufacturer': 'Sun Pharmaceutical Industries',
            'createdAt': datetime.utcnow()
        },
        {
            'medicineName': 'Vitamin C Tablets',
            'brand': 'Himalaya',
            'category': 'Vitamin Supplements',
            'price': 150,
            'stock': 50,
            'description': 'Himalaya Vitamin C 1000mg tablets for immunity and antioxidant support.',
            'image': '',
            'expiryDate': '2028-03-31',
            'manufacturer': 'Himalaya Wellness',
            'createdAt': datetime.utcnow()
        },
        {
            'medicineName': 'Cetirizine',
            'brand': "Dr. Reddy's",
            'category': 'Allergy',
            'price': 65,
            'stock': 150,
            'description': 'Cetirizine 10mg tablets for allergy relief. Non-drowsy formula.',
            'image': '',
            'expiryDate': '2027-11-30',
            'manufacturer': "Dr. Reddy's Laboratories",
            'createdAt': datetime.utcnow()
        },
        {
            'medicineName': 'Moisturizing Cream',
            'brand': 'Nivea',
            'category': 'Skin Care',
            'price': 220,
            'stock': 40,
            'description': 'Nivea Soft Moisturizing Cream for daily skin hydration.',
            'image': '',
            'expiryDate': '2028-06-30',
            'manufacturer': 'Nivea India',
            'createdAt': datetime.utcnow()
        },
        {
            'medicineName': 'Baby Lotion',
            'brand': "Johnson's",
            'category': 'Baby Care',
            'price': 180,
            'stock': 70,
            'description': "Johnson's Baby Lotion for gentle moisturizing of baby skin.",
            'image': '',
            'expiryDate': '2028-01-31',
            'manufacturer': "Johnson & Johnson",
            'createdAt': datetime.utcnow()
        },
        {
            'medicineName': 'Ibuprofen 400',
            'brand': 'Sun Pharma',
            'category': 'Pain Relief',
            'price': 55,
            'stock': 15,
            'description': 'Ibuprofen 400mg for pain and inflammation relief.',
            'image': '',
            'expiryDate': '2027-08-31',
            'manufacturer': 'Sun Pharmaceutical Industries',
            'createdAt': datetime.utcnow()
        },
    ]
    med_result = medicines_collection.insert_many(medicines)
    print(f"Inserted {len(med_result.inserted_ids)} medicines")

    rahul = users_collection.find_one({'email': 'rahul@gmail.com'})
    priya = users_collection.find_one({'email': 'priya@gmail.com'})
    paracetamol = medicines_collection.find_one({'medicineName': 'Paracetamol 650'})
    vitc = medicines_collection.find_one({'medicineName': 'Vitamin C Tablets'})

    orders = [
        {
            'userId': str(rahul['_id']),
            'userName': 'Rahul Sharma',
            'items': [{'medicineId': str(paracetamol['_id']), 'quantity': 2, 'price': paracetamol['price']}],
            'totalAmount': 90,
            'paymentMethod': 'Cash on Delivery',
            'status': 'Pending',
            'address': '123 MG Road, Mumbai, Maharashtra',
            'createdAt': datetime.utcnow()
        },
        {
            'userId': str(priya['_id']),
            'userName': 'Priya Verma',
            'items': [{'medicineId': str(vitc['_id']), 'quantity': 1, 'price': vitc['price']}],
            'totalAmount': 150,
            'paymentMethod': 'Cash on Delivery',
            'status': 'Delivered',
            'address': '456 Park Street, Delhi',
            'createdAt': datetime.utcnow()
        }
    ]
    order_result = orders_collection.insert_many(orders)
    print(f"Inserted {len(order_result.inserted_ids)} orders")

    print("\nSeeding complete!")
    print("\nLogin Credentials:")
    print("  Admin:   admin@pharmacy.com / admin123")
    print("  Customer: rahul@gmail.com / rahul123")
    print("  Customer: priya@gmail.com / priya123")


if __name__ == '__main__':
    seed()
