
from django.contrib import admin
from .models import Product, CartItem, Order, OrderItem


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = ('name', 'price', 'category', 'stock')
    search_fields = ('name', 'category')
    list_filter = ('category',)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):

    list_display = ('user', 'product', 'quantity', 'created_at')
    list_filter = ('created_at',)


# Show order products inside Order details
class OrderItemInline(admin.TabularInline):

    model = OrderItem
    extra = 0



@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'full_name',
        'phone',
        'total_amount',
        'payment_method_display',
        'status',
        'created_at'
    )

    list_filter = (
        'status',
        'payment_method',
        'created_at'
    )

    search_fields = ('full_name', 'phone', 'user__username')

    list_editable = ('status',)

    inlines = [OrderItemInline]

    @admin.display(description='Payment Method')
    def payment_method_display(self, obj):
        return obj.get_payment_method_display()

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):

    list_display = ('order', 'product', 'quantity', 'price')
