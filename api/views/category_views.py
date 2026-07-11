import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from bson import ObjectId
from api.db import categories_collection
from api.utils import login_required, admin_required


@csrf_exempt
def get_categories(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        categories = []
        for cat in categories_collection.find():
            categories.append({
                'id': str(cat['_id']),
                'categoryName': cat['categoryName'],
                'description': cat.get('description', '')
            })
        return JsonResponse({'categories': categories})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def get_category(request, category_id):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        cat = categories_collection.find_one({'_id': ObjectId(category_id)})
        if not cat:
            return JsonResponse({'error': 'Category not found'}, status=404)
        return JsonResponse({
            'category': {
                'id': str(cat['_id']),
                'categoryName': cat['categoryName'],
                'description': cat.get('description', '')
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@admin_required
def create_category(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        data = json.loads(request.body)
        name = data.get('categoryName', '').strip()
        description = data.get('description', '').strip()

        if not name:
            return JsonResponse({'error': 'Category name is required'}, status=400)

        if categories_collection.find_one({'categoryName': name}):
            return JsonResponse({'error': 'Category already exists'}, status=400)

        category = {
            'categoryName': name,
            'description': description
        }
        result = categories_collection.insert_one(category)
        return JsonResponse({
            'message': 'Category created successfully',
            'category': {
                'id': str(result.inserted_id),
                'categoryName': name,
                'description': description
            }
        }, status=201)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@admin_required
def update_category(request, category_id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        data = json.loads(request.body)
        cat = categories_collection.find_one({'_id': ObjectId(category_id)})
        if not cat:
            return JsonResponse({'error': 'Category not found'}, status=404)

        update_fields = {}
        if 'categoryName' in data:
            update_fields['categoryName'] = data['categoryName'].strip()
        if 'description' in data:
            update_fields['description'] = data['description'].strip()

        if update_fields:
            categories_collection.update_one(
                {'_id': ObjectId(category_id)},
                {'$set': update_fields}
            )
        return JsonResponse({'message': 'Category updated successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@admin_required
def delete_category(request, category_id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        cat = categories_collection.find_one({'_id': ObjectId(category_id)})
        if not cat:
            return JsonResponse({'error': 'Category not found'}, status=404)
        categories_collection.delete_one({'_id': ObjectId(category_id)})
        return JsonResponse({'message': 'Category deleted successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
