import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from bson import ObjectId
from datetime import datetime
from api.db import users_collection
from api.utils import hash_password, check_password, generate_token, login_required


@csrf_exempt
def register(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        data = json.loads(request.body)
        name = data.get('name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        phone = data.get('phone', '')
        address = data.get('address', '')

        if not name or not email or not password:
            return JsonResponse({'error': 'Name, email and password are required'}, status=400)

        if users_collection.find_one({'email': email}):
            return JsonResponse({'error': 'Email already registered'}, status=400)

        user = {
            'name': name,
            'email': email,
            'phone': phone,
            'address': address,
            'password': hash_password(password),
            'role': 'customer',
            'isBlocked': False,
            'createdAt': datetime.utcnow()
        }
        result = users_collection.insert_one(user)
        token = generate_token(result.inserted_id, 'customer')
        return JsonResponse({
            'message': 'Registration successful',
            'token': token,
            'user': {
                'id': str(result.inserted_id),
                'name': name,
                'email': email,
                'role': 'customer'
            }
        }, status=201)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def login(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        data = json.loads(request.body)
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')

        if not email or not password:
            return JsonResponse({'error': 'Email and password are required'}, status=400)

        user = users_collection.find_one({'email': email})
        if not user or not check_password(password, user['password']):
            return JsonResponse({'error': 'Invalid email or password'}, status=401)

        if user.get('isBlocked'):
            return JsonResponse({'error': 'Account is blocked. Contact admin.'}, status=403)

        token = generate_token(user['_id'], user['role'])
        return JsonResponse({
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': str(user['_id']),
                'name': user['name'],
                'email': user['email'],
                'role': user['role'],
                'phone': user.get('phone', ''),
                'address': user.get('address', '')
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
def logout(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    return JsonResponse({'message': 'Logged out successfully'})


@csrf_exempt
@login_required
def profile(request):
    if request.method == 'GET':
        user = request.user
        return JsonResponse({
            'user': {
                'id': str(user['_id']),
                'name': user['name'],
                'email': user['email'],
                'phone': user.get('phone', ''),
                'address': user.get('address', ''),
                'role': user['role'],
                'createdAt': str(user.get('createdAt', ''))
            }
        })
    elif request.method == 'PUT':
        try:
            data = json.loads(request.body)
            user = request.user
            update_fields = {}
            if 'name' in data:
                update_fields['name'] = data['name']
            if 'phone' in data:
                update_fields['phone'] = data['phone']
            if 'address' in data:
                update_fields['address'] = data['address']
            if 'password' in data and data['password']:
                update_fields['password'] = hash_password(data['password'])

            if update_fields:
                users_collection.update_one(
                    {'_id': user['_id']},
                    {'$set': update_fields}
                )
            return JsonResponse({'message': 'Profile updated successfully'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Method not allowed'}, status=405)
