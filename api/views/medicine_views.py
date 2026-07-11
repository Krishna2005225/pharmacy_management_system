import json
import os
import uuid
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from bson import ObjectId
from datetime import datetime
from api.db import medicines_collection
from api.utils import login_required, admin_required


def serialize_medicine(med):
    return {
        'id': str(med['_id']),
        'medicineName': med.get('medicineName', ''),
        'brand': med.get('brand', ''),
        'category': med.get('category', ''),
        'price': med.get('price', 0),
        'stock': med.get('stock', 0),
        'description': med.get('description', ''),
        'image': med.get('image', ''),
        'expiryDate': med.get('expiryDate', ''),
        'manufacturer': med.get('manufacturer', '')
    }


@csrf_exempt
def get_medicines(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        query = {}
        category = request.GET.get('category', '')
        search = request.GET.get('q', '')
        sort_by = request.GET.get('sort', 'medicineName')
        min_price = request.GET.get('min_price', '')
        max_price = request.GET.get('max_price', '')

        if category:
            query['category'] = category
        if search:
            query['$or'] = [
                {'medicineName': {'$regex': search, '$options': 'i'}},
                {'brand': {'$regex': search, '$options': 'i'}},
                {'description': {'$regex': search, '$options': 'i'}}
            ]
        if min_price:
            query.setdefault('price', {})['$gte'] = float(min_price)
        if max_price:
            query.setdefault('price', {})['$lte'] = float(max_price)

        sort_dir = 1
        if sort_by == 'price_desc':
            sort_field = 'price'
            sort_dir = -1
        elif sort_by == 'price_asc':
            sort_field = 'price'
            sort_dir = 1
        elif sort_by == 'name_desc':
            sort_field = 'medicineName'
            sort_dir = -1
        else:
            sort_field = 'medicineName'
            sort_dir = 1

        medicines = []
        for med in medicines_collection.find(query).sort(sort_field, sort_dir):
            medicines.append(serialize_medicine(med))
        return JsonResponse({'medicines': medicines})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def get_medicine(request, medicine_id):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        med = medicines_collection.find_one({'_id': ObjectId(medicine_id)})
        if not med:
            return JsonResponse({'error': 'Medicine not found'}, status=404)
        return JsonResponse({'medicine': serialize_medicine(med)})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@admin_required
def create_medicine(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        data = json.loads(request.body)
        name = data.get('medicineName', '').strip()
        brand = data.get('brand', '').strip()
        category = data.get('category', '').strip()
        price = data.get('price', 0)
        stock = data.get('stock', 0)

        if not name or not price:
            return JsonResponse({'error': 'Medicine name and price are required'}, status=400)

        medicine = {
            'medicineName': name,
            'brand': brand,
            'category': category,
            'price': float(price),
            'stock': int(stock),
            'description': data.get('description', ''),
            'image': data.get('image', ''),
            'expiryDate': data.get('expiryDate', ''),
            'manufacturer': data.get('manufacturer', ''),
            'createdAt': datetime.utcnow()
        }
        result = medicines_collection.insert_one(medicine)
        medicine['_id'] = result.inserted_id
        return JsonResponse({
            'message': 'Medicine added successfully',
            'medicine': serialize_medicine(medicine)
        }, status=201)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@admin_required
def update_medicine(request, medicine_id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        med = medicines_collection.find_one({'_id': ObjectId(medicine_id)})
        if not med:
            return JsonResponse({'error': 'Medicine not found'}, status=404)

        data = json.loads(request.body)
        update_fields = {}
        for field in ['medicineName', 'brand', 'category', 'description', 'image', 'expiryDate', 'manufacturer']:
            if field in data:
                update_fields[field] = data[field]
        if 'price' in data:
            update_fields['price'] = float(data['price'])
        if 'stock' in data:
            update_fields['stock'] = int(data['stock'])

        if update_fields:
            medicines_collection.update_one(
                {'_id': ObjectId(medicine_id)},
                {'$set': update_fields}
            )
        return JsonResponse({'message': 'Medicine updated successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@admin_required
def delete_medicine(request, medicine_id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        med = medicines_collection.find_one({'_id': ObjectId(medicine_id)})
        if not med:
            return JsonResponse({'error': 'Medicine not found'}, status=404)
        medicines_collection.delete_one({'_id': ObjectId(medicine_id)})
        return JsonResponse({'message': 'Medicine deleted successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def search_medicines(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        query_str = request.GET.get('q', '')
        if not query_str:
            return JsonResponse({'medicines': []})
        query = {
            '$or': [
                {'medicineName': {'$regex': query_str, '$options': 'i'}},
                {'brand': {'$regex': query_str, '$options': 'i'}},
                {'category': {'$regex': query_str, '$options': 'i'}},
                {'description': {'$regex': query_str, '$options': 'i'}}
            ]
        }
        medicines = []
        for med in medicines_collection.find(query):
            medicines.append(serialize_medicine(med))
        return JsonResponse({'medicines': medicines})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def medicines_by_category(request, category):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        medicines = []
        for med in medicines_collection.find({'category': category}):
            medicines.append(serialize_medicine(med))
        return JsonResponse({'medicines': medicines})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def low_stock_medicines(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        threshold = int(request.GET.get('threshold', 20))
        medicines = []
        for med in medicines_collection.find({'stock': {'$lte': threshold}}).sort('stock', 1):
            medicines.append(serialize_medicine(med))
        return JsonResponse({'medicines': medicines})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@admin_required
def upload_medicine_image(request, medicine_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        med = medicines_collection.find_one({'_id': ObjectId(medicine_id)})
        if not med:
            return JsonResponse({'error': 'Medicine not found'}, status=404)

        if 'image' not in request.FILES:
            return JsonResponse({'error': 'No image file provided'}, status=400)

        image_file = request.FILES['image']
        ext = os.path.splitext(image_file.name)[1].lower()
        if ext not in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            return JsonResponse({'error': 'Unsupported image format'}, status=400)

        upload_dir = os.path.join(settings.MEDIA_ROOT, 'medicine_images')
        os.makedirs(upload_dir, exist_ok=True)

        filename = f"{uuid.uuid4().hex}{ext}"
        filepath = os.path.join(upload_dir, filename)
        with open(filepath, 'wb+') as f:
            for chunk in image_file.chunks():
                f.write(chunk)

        image_url = f"/media/medicine_images/{filename}"
        medicines_collection.update_one(
            {'_id': ObjectId(medicine_id)},
            {'$set': {'image': image_url}}
        )
        return JsonResponse({'message': 'Image uploaded successfully', 'image': image_url})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
