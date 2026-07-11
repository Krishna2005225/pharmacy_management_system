import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from bson import ObjectId
from api.db import cart_collection, medicines_collection
from api.utils import login_required


@csrf_exempt
@login_required
def get_cart(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        user_id = str(request.user['_id'])
        cart = cart_collection.find_one({'userId': user_id})
        if not cart:
            return JsonResponse({'cart': {'items': [], 'total': 0}})

        items = []
        for item in cart.get('items', []):
            med = medicines_collection.find_one({'_id': ObjectId(item['medicineId'])})
            items.append({
                'medicineId': item['medicineId'],
                'medicineName': med['medicineName'] if med else 'Unknown',
                'brand': med['brand'] if med else '',
                'price': item['price'],
                'quantity': item['quantity'],
                'image': med.get('image', '') if med else '',
                'subtotal': item['price'] * item['quantity']
            })
        return JsonResponse({
            'cart': {
                'id': str(cart['_id']),
                'items': items,
                'total': cart.get('total', 0)
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@login_required
def add_to_cart(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        data = json.loads(request.body)
        medicine_id = data.get('medicineId', '')
        quantity = int(data.get('quantity', 1))

        if not medicine_id:
            return JsonResponse({'error': 'Medicine ID is required'}, status=400)

        med = medicines_collection.find_one({'_id': ObjectId(medicine_id)})
        if not med:
            return JsonResponse({'error': 'Medicine not found'}, status=404)

        if med['stock'] < quantity:
            return JsonResponse({'error': 'Insufficient stock'}, status=400)

        user_id = str(request.user['_id'])
        cart = cart_collection.find_one({'userId': user_id})

        if not cart:
            cart = {
                'userId': user_id,
                'items': [{'medicineId': medicine_id, 'quantity': quantity, 'price': med['price']}],
                'total': med['price'] * quantity
            }
            cart_collection.insert_one(cart)
        else:
            items = cart.get('items', [])
            found = False
            for item in items:
                if item['medicineId'] == medicine_id:
                    item['quantity'] += quantity
                    found = True
                    break
            if not found:
                items.append({'medicineId': medicine_id, 'quantity': quantity, 'price': med['price']})

            total = sum(item['price'] * item['quantity'] for item in items)
            cart_collection.update_one(
                {'_id': cart['_id']},
                {'$set': {'items': items, 'total': total}}
            )

        return JsonResponse({'message': 'Item added to cart'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@login_required
def update_cart(request):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        data = json.loads(request.body)
        medicine_id = data.get('medicineId', '')
        quantity = int(data.get('quantity', 1))

        if quantity < 1:
            return JsonResponse({'error': 'Quantity must be at least 1'}, status=400)

        user_id = str(request.user['_id'])
        cart = cart_collection.find_one({'userId': user_id})
        if not cart:
            return JsonResponse({'error': 'Cart is empty'}, status=404)

        items = cart.get('items', [])
        for item in items:
            if item['medicineId'] == medicine_id:
                item['quantity'] = quantity
                break
        else:
            return JsonResponse({'error': 'Item not in cart'}, status=404)

        total = sum(item['price'] * item['quantity'] for item in items)
        cart_collection.update_one(
            {'_id': cart['_id']},
            {'$set': {'items': items, 'total': total}}
        )
        return JsonResponse({'message': 'Cart updated successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@login_required
def remove_from_cart(request, medicine_id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        user_id = str(request.user['_id'])
        cart = cart_collection.find_one({'userId': user_id})
        if not cart:
            return JsonResponse({'error': 'Cart is empty'}, status=404)

        items = cart.get('items', [])
        items = [item for item in items if item['medicineId'] != medicine_id]
        total = sum(item['price'] * item['quantity'] for item in items)

        cart_collection.update_one(
            {'_id': cart['_id']},
            {'$set': {'items': items, 'total': total}}
        )
        return JsonResponse({'message': 'Item removed from cart'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@login_required
def clear_cart(request):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        user_id = str(request.user['_id'])
        cart = cart_collection.find_one({'userId': user_id})
        if cart:
            cart_collection.update_one(
                {'_id': cart['_id']},
                {'$set': {'items': [], 'total': 0}}
            )
        return JsonResponse({'message': 'Cart cleared'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
