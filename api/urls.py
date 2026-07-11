from django.urls import path
from api.views import auth_views, category_views, medicine_views, cart_views, order_views, dashboard_views, user_views

urlpatterns = [
    path('register/', auth_views.register, name='register'),
    path('login/', auth_views.login, name='login'),
    path('logout/', auth_views.logout, name='logout'),
    path('profile/', auth_views.profile, name='profile'),

    path('categories/', category_views.get_categories, name='categories'),
    path('categories/<str:category_id>/', category_views.get_category, name='category'),
    path('categories/create/', category_views.create_category, name='create_category'),
    path('categories/<str:category_id>/update/', category_views.update_category, name='update_category'),
    path('categories/<str:category_id>/delete/', category_views.delete_category, name='delete_category'),

    path('medicines/', medicine_views.get_medicines, name='medicines'),
    path('medicines/search/', medicine_views.search_medicines, name='search_medicines'),
    path('medicines/low-stock/', medicine_views.low_stock_medicines, name='low_stock'),
    path('medicines/category/<str:category>/', medicine_views.medicines_by_category, name='medicines_by_category'),
    path('medicines/<str:medicine_id>/', medicine_views.get_medicine, name='medicine'),
    path('medicines/create/', medicine_views.create_medicine, name='create_medicine'),
    path('medicines/<str:medicine_id>/update/', medicine_views.update_medicine, name='update_medicine'),
    path('medicines/<str:medicine_id>/delete/', medicine_views.delete_medicine, name='delete_medicine'),
    path('medicines/<str:medicine_id>/upload-image/', medicine_views.upload_medicine_image, name='upload_medicine_image'),

    path('cart/', cart_views.get_cart, name='cart'),
    path('cart/add/', cart_views.add_to_cart, name='add_to_cart'),
    path('cart/update/', cart_views.update_cart, name='update_cart'),
    path('cart/remove/<str:medicine_id>/', cart_views.remove_from_cart, name='remove_from_cart'),
    path('cart/clear/', cart_views.clear_cart, name='clear_cart'),

    path('orders/', order_views.get_orders, name='orders'),
    path('orders/create/', order_views.create_order, name='create_order'),
    path('orders/<str:order_id>/', order_views.get_order, name='order'),
    path('orders/<str:order_id>/update/', order_views.update_order, name='update_order'),
    path('orders/<str:order_id>/delete/', order_views.delete_order, name='delete_order'),

    path('dashboard/', dashboard_views.dashboard, name='dashboard'),
    path('dashboard/revenue/', dashboard_views.revenue, name='revenue'),
    path('dashboard/low-stock/', dashboard_views.low_stock, name='dashboard_low_stock'),
    path('dashboard/recent-orders/', dashboard_views.recent_orders, name='recent_orders'),
    path('users/', dashboard_views.get_all_users, name='users'),
    path('users/<str:user_id>/block/', user_views.block_user, name='block_user'),
    path('users/<str:user_id>/activate/', user_views.activate_user, name='activate_user'),
    path('users/<str:user_id>/delete/', user_views.delete_user, name='delete_user'),
]
