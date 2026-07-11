from django.http import JsonResponse
from api.db import medicines_collection, categories_collection, orders_collection, users_collection
from api.utils import admin_required


@admin_required
def dashboard(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        total_medicines = medicines_collection.count_documents({})
        total_categories = categories_collection.count_documents({})
        total_orders = orders_collection.count_documents({})
        total_users = users_collection.count_documents({'role': 'customer'})

        pipeline = [{'$group': {'_id': None, 'total': {'$sum': '$totalAmount'}}}]
        result = list(orders_collection.aggregate(pipeline))
        total_revenue = result[0]['total'] if result else 0

        pending_orders = orders_collection.count_documents({'status': 'Pending'})
        delivered_orders = orders_collection.count_documents({'status': 'Delivered'})

        low_stock = medicines_collection.count_documents({'stock': {'$lte': 20}})

        return JsonResponse({
            'totalMedicines': total_medicines,
            'totalCategories': total_categories,
            'totalOrders': total_orders,
            'totalUsers': total_users,
            'totalRevenue': total_revenue,
            'pendingOrders': pending_orders,
            'deliveredOrders': delivered_orders,
            'lowStockMedicines': low_stock
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@admin_required
def revenue(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        pipeline = [{'$group': {'_id': None, 'total': {'$sum': '$totalAmount'}}}]
        result = list(orders_collection.aggregate(pipeline))
        total = result[0]['total'] if result else 0
        return JsonResponse({'totalRevenue': total})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@admin_required
def low_stock(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        from api.views.medicine_views import serialize_medicine
        threshold = int(request.GET.get('threshold', 20))
        medicines = []
        for med in medicines_collection.find({'stock': {'$lte': threshold}}).sort('stock', 1):
            medicines.append(serialize_medicine(med))
        return JsonResponse({'medicines': medicines})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@admin_required
def recent_orders(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        from api.views.order_views import serialize_order
        limit = int(request.GET.get('limit', 10))
        orders = list(orders_collection.find().sort('createdAt', -1).limit(limit))
        return JsonResponse({'orders': [serialize_order(o) for o in orders]})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@admin_required
def get_all_users(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        users = []
        for u in users_collection.find():
            users.append({
                'id': str(u['_id']),
                'name': u.get('name', ''),
                'email': u.get('email', ''),
                'phone': u.get('phone', ''),
                'role': u.get('role', 'customer'),
                'isBlocked': u.get('isBlocked', False),
                'createdAt': str(u.get('createdAt', ''))
            })
        return JsonResponse({'users': users})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
