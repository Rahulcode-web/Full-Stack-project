
from django.urls import path
from . import views

    
urlpatterns = [
    path('', views.home, name='home'),

    path(
        'product/<int:id>/',
        views.product_detail,
        name='product_detail'
    ),

    path('register/', views.register, name='register'), 
    path('add-to-cart/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart, name='cart'),
    path('update-cart/<int:id>/', views.update_cart, name='update_cart'),
    path('remove-cart/<int:id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('order-success/<int:order_id>/',views.order_success,name='order_success'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('manage-products/', views.manage_products, name='manage_products'),
    path('add-product/', views.add_product, name='add_product'),
    path('edit-product/<int:id>/', views.edit_product, name='edit_product'),
    path('delete-product/<int:id>/', views.delete_product, name='delete_product'),
    path('manage-orders/',views.manage_orders,name='manage_orders'),
    path('update-order-status/<int:id>/',views.update_order_status,name='update_order_status'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('manage-users/', views.manage_users, name='manage_users'),
    path('cancel-order/<int:id>/',views.cancel_order,name='cancel_order'),
    
]





