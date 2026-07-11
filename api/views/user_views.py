import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from bson import ObjectId
from api.db import users_collection
from api.utils import admin_required


@csrf_exempt
@admin_required
def block_user(request, user_id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        user = users_collection.find_one({'_id': ObjectId(user_id)})
        if not user:
            return JsonResponse({'error': 'User not found'}, status=404)
        if user.get('role') == 'admin':
            return JsonResponse({'error': 'Cannot block admin'}, status=400)
        users_collection.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'isBlocked': True}}
        )
        return JsonResponse({'message': 'User blocked successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@admin_required
def activate_user(request, user_id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        user = users_collection.find_one({'_id': ObjectId(user_id)})
        if not user:
            return JsonResponse({'error': 'User not found'}, status=404)
        users_collection.update_one(
            {'_id': ObjectId(user_id)},
            {'$set': {'isBlocked': False}}
        )
        return JsonResponse({'message': 'User activated successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@admin_required
def delete_user(request, user_id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        user = users_collection.find_one({'_id': ObjectId(user_id)})
        if not user:
            return JsonResponse({'error': 'User not found'}, status=404)
        if user.get('role') == 'admin':
            return JsonResponse({'error': 'Cannot delete admin'}, status=400)
        users_collection.delete_one({'_id': ObjectId(user_id)})
        return JsonResponse({'message': 'User deleted successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
