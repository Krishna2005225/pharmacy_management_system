import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from bson import ObjectId
from datetime import datetime
from api.db import orders_collection, cart_collection, medicines_collection
from api.utils import login_required, admin_required


def serialize_order(order):
    items = []
    for item in order.get('items', []):
        med = medicines_collection.find_one({'_id': ObjectId(item['medicineId'])})
        items.append({
            'medicineId': item['medicineId'],
            'medicineName': med['medicineName'] if med else 'Unknown',
            'quantity': item.get('quantity', 1),
            'price': med['price'] if med else 0
        })
    return {
        'id': str(order['_id']),
        'userId': order.get('userId', ''),
        'userName': order.get('userName', ''),
        'items': items,
        'totalAmount': order.get('totalAmount', 0),
        'paymentMethod': order.get('paymentMethod', 'Cash on Delivery'),
        'status': order.get('status', 'Pending'),
        'createdAt': str(order.get('createdAt', '')),
        'address': order.get('address', '')
    }


@csrf_exempt
@login_required
def get_orders(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        user = request.user
        if user.get('role') == 'admin':
            orders = list(orders_collection.find().sort('createdAt', -1))
        else:
            orders = list(orders_collection.find({'userId': str(user['_id'])}).sort('createdAt', -1))
        return JsonResponse({'orders': [serialize_order(o) for o in orders]})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@login_required
def get_order(request, order_id):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        order = orders_collection.find_one({'_id': ObjectId(order_id)})
        if not order:
            return JsonResponse({'error': 'Order not found'}, status=404)
        user = request.user
        if user.get('role') != 'admin' and order.get('userId') != str(user['_id']):
            return JsonResponse({'error': 'Access denied'}, status=403)
        return JsonResponse({'order': serialize_order(order)})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@login_required
def create_order(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        data = json.loads(request.body)
        user = request.user
        user_id = str(user['_id'])

        cart = cart_collection.find_one({'userId': user_id})
        if not cart or not cart.get('items'):
            return JsonResponse({'error': 'Cart is empty'}, status=400)

        items = cart['items']
        for item in items:
            med = medicines_collection.find_one({'_id': ObjectId(item['medicineId'])})
            if not med or med['stock'] < item['quantity']:
                return JsonResponse({'error': f'Insufficient stock for {med["medicineName"] if med else "Unknown"}'}, status=400)

        for item in items:
            medicines_collection.update_one(
                {'_id': ObjectId(item['medicineId'])},
                {'$inc': {'stock': -item['quantity']}}
            )

        order = {
            'userId': user_id,
            'userName': user.get('name', ''),
            'items': items,
            'totalAmount': cart['total'],
            'paymentMethod': data.get('paymentMethod', 'Cash on Delivery'),
            'status': 'Pending',
            'address': data.get('address', user.get('address', '')),
            'createdAt': datetime.utcnow()
        }
        result = orders_collection.insert_one(order)
        cart_collection.update_one(
            {'_id': cart['_id']},
            {'$set': {'items': [], 'total': 0}}
        )

        order['_id'] = result.inserted_id
        return JsonResponse({
            'message': 'Order placed successfully',
            'order': serialize_order(order)
        }, status=201)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@admin_required
def update_order(request, order_id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        order = orders_collection.find_one({'_id': ObjectId(order_id)})
        if not order:
            return JsonResponse({'error': 'Order not found'}, status=404)

        data = json.loads(request.body)
        update_fields = {}
        if 'status' in data:
            update_fields['status'] = data['status']

        if update_fields:
            orders_collection.update_one(
                {'_id': ObjectId(order_id)},
                {'$set': update_fields}
            )
        return JsonResponse({'message': 'Order updated successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@login_required
def delete_order(request, order_id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        order = orders_collection.find_one({'_id': ObjectId(order_id)})
        if not order:
            return JsonResponse({'error': 'Order not found'}, status=404)

        user = request.user
        if user.get('role') != 'admin':
            if order.get('userId') != str(user['_id']):
                return JsonResponse({'error': 'Access denied'}, status=403)
            if order.get('status') not in ['Pending']:
                return JsonResponse({'error': 'Cannot cancel order after dispatch'}, status=400)

        if order.get('status') in ['Pending']:
            for item in order.get('items', []):
                medicines_collection.update_one(
                    {'_id': ObjectId(item['medicineId'])},
                    {'$inc': {'stock': item['quantity']}}
                )

        orders_collection.delete_one({'_id': ObjectId(order_id)})
        return JsonResponse({'message': 'Order cancelled successfully'})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
