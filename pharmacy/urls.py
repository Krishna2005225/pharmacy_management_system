from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),

    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    path('login/', TemplateView.as_view(template_name='login.html'), name='login_page'),
    path('register/', TemplateView.as_view(template_name='register.html'), name='register_page'),
    path('medicines/', TemplateView.as_view(template_name='medicines.html'), name='medicines_page'),
    path('medicines/<str:medicine_id>/', TemplateView.as_view(template_name='medicine_detail.html'), name='medicine_detail_page'),
    path('cart/', TemplateView.as_view(template_name='cart.html'), name='cart_page'),
    path('checkout/', TemplateView.as_view(template_name='checkout.html'), name='checkout_page'),
    path('orders/', TemplateView.as_view(template_name='orders.html'), name='orders_page'),
    path('profile/', TemplateView.as_view(template_name='profile.html'), name='profile_page'),
    path('forgot-password/', TemplateView.as_view(template_name='forgot_password.html'), name='forgot_password_page'),
    path('admin-dashboard/', TemplateView.as_view(template_name='admin/dashboard.html'), name='admin_dashboard'),
    path('admin-medicines/', TemplateView.as_view(template_name='admin/medicines.html'), name='admin_medicines'),
    path('admin-categories/', TemplateView.as_view(template_name='admin/categories.html'), name='admin_categories'),
    path('admin-users/', TemplateView.as_view(template_name='admin/users.html'), name='admin_users'),
    path('admin-orders/', TemplateView.as_view(template_name='admin/orders.html'), name='admin_orders'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
