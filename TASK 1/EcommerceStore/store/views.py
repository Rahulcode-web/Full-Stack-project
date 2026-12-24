
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login,get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import transaction
from django.core.paginator import Paginator
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from .models import Product, CartItem, Order, OrderItem
from .forms import ProductForm


# Home Page with Search, Filter, Sorting and Pagination
def home(request):

    products = Product.objects.all()

    search_query = request.GET.get('search', '')
    selected_category = request.GET.get('category', '')
    selected_sort = request.GET.get('sort', 'newest')

    # Search
    if search_query:
        products = products.filter(
            name__icontains=search_query
        )

    # Category Filter
    if selected_category:
        products = products.filter(
            category=selected_category
        )

    # Sorting
    if selected_sort == 'price_low':
        products = products.order_by('price')

    elif selected_sort == 'price_high':
        products = products.order_by('-price')

    elif selected_sort == 'name':
        products = products.order_by('name')

    else:
        products = products.order_by('-created_at')

    # Pagination: 8 products per page
    paginator = Paginator(products, 8)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)

    categories = Product.objects.values_list(
        'category', flat=True
    ).distinct()

    return render(request, 'store/home.html', {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'selected_category': selected_category,
        'selected_sort': selected_sort
    })



# Product Details Page
def product_detail(request, id):

    product = get_object_or_404(Product, id=id)

    return render(request, 'store/product_detail.html', {
        'product': product
    })


# User Registration
def register(request):

    if request.method == 'POST':

        form = UserCreationForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            return redirect('home')

    else:

        form = UserCreationForm()

    return render(request, 'store/register.html', {
        'form': form
    })

# Add Product to Cart
@login_required
@require_POST
def add_to_cart(request, id):

    print("Add to cart view called")
    print("Logged in user:", request.user.username)
    print("Product ID:", id)

    product = get_object_or_404(Product, id=id)

    # Check product stock
    if product.stock <= 0:
        messages.error(request, "Product is out of stock!")
        return redirect('home')

    cart_item, created = CartItem.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )

    if not created:

        if cart_item.quantity < product.stock:
            cart_item.quantity += 1
            cart_item.save()

        else:
            messages.error(
                request,
                "Maximum available stock reached!"
            )
            return redirect('cart')

    print("Cart item saved successfully")

    messages.success(
        request,
        "Product successfully added to cart!"
    )

    return redirect('cart')


# View E-commerce store
@login_required
def cart(request):

    cart_items = CartItem.objects.filter(
        user=request.user
    ).select_related('product')

    total = sum(
        (item.subtotal() for item in cart_items),
        start=0
    )

    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


# Update Cart Quantity
@login_required
@require_POST
def update_cart(request, id):

    item = get_object_or_404(
        CartItem,
        id=id,
        user=request.user
    )

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity < 1:
        item.delete()

    elif quantity <= item.product.stock:
        item.quantity = quantity
        item.save()

    else:
        messages.error(request, "Requested quantity is not available.")

    return redirect('cart')


# Remove Product from Cart
@login_required
@require_POST
def remove_from_cart(request, id):

    item = get_object_or_404(
        CartItem,
        id=id,
        user=request.user
    )

    item.delete()

    return redirect('cart')

# Checkout Page
@login_required
def checkout(request):

    cart_items = CartItem.objects.filter(
        user=request.user
    ).select_related('product')

    if not cart_items.exists():
        messages.error(request, "Your cart is empty!")
        return redirect('cart')

    total = sum(
        (item.subtotal() for item in cart_items),
        start=0
    )

    if request.method == 'POST':

        full_name = request.POST.get('full_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        payment_method = request.POST.get('payment_method', 'COD')

        if not full_name or not phone or not address:
            messages.error(request, "Please fill all fields!")
            return render(request, 'store/checkout.html', {
                'cart_items': cart_items,
                'total': total
            })

        # Check stock before placing order
        for item in cart_items:
            if item.quantity > item.product.stock:
                messages.error(
                    request,
                    f"Insufficient stock for {item.product.name}!"
                )
                return redirect('cart')

        with transaction.atomic():

            order = Order.objects.create(
                user=request.user,
                full_name=full_name,
                phone=phone,
                address=address,
                total_amount=total,
                payment_method=payment_method
            )

            for item in cart_items:

                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )

                item.product.stock -= item.quantity
                item.product.save()

            cart_items.delete()

        messages.success(request, "Your order has been placed successfully!")

        return redirect('order_success', order_id=order.id)

    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'total': total
    })


# Order Success Page
@login_required
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(request, 'store/order_success.html', {
        'order': order
    })

# My Orders Page
@login_required
def my_orders(request):

    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related(
        'items__product'
    ).order_by('-created_at')

    return render(request, 'store/my_orders.html', {
        'orders': orders
    })
    
def cancel_order(request, id):

    with transaction.atomic():

        order = get_object_or_404(
            Order.objects.select_for_update(),
            id=id,
            user=request.user
        )

        if order.status != 'Pending':
            messages.error(
                request,
                "Only pending orders can be cancelled!"
            )
            return redirect('my_orders')

        order_items = order.items.select_related('product')

        for item in order_items:
            if item.product:
                item.product.stock += item.quantity
                item.product.save(update_fields=['stock'])

        order.status = 'Cancelled'
        order.save(update_fields=['status'])

    messages.success(
        request,
        "Your order has been cancelled successfully!"
    )

    return redirect('my_orders')

# Custom Product Management Dashboard

@staff_member_required
def manage_products(request):

    products = Product.objects.all().order_by('-id')

    return render(request, 'store/manage_products.html', {
        'products': products
    })


# Add Product
@staff_member_required
def add_product(request):

    if request.method == 'POST':
        form = ProductForm(request.POST,  request.FILES,)

        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully!')
            return redirect('manage_products')

    else:
        form = ProductForm()

    return render(request, 'store/product_form.html', {
        'form': form,
        'title': 'Add Product'
    })


# Edit Product
@staff_member_required
def edit_product(request, id):

    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES ,instance=product)

        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('manage_products')

    else:
        form = ProductForm(instance=product)

    return render(request, 'store/product_form.html', {
        'form': form,
        'title': 'Edit Product'
    })


# Delete Product
@staff_member_required
def delete_product(request, id):

    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully!')
        return redirect('manage_products')

    return render(request, 'store/product_confirm_delete.html', {
        'product': product
    })

# Custom Order Management Dashboard

@staff_member_required
def manage_orders(request):

    orders = Order.objects.all().order_by('-created_at')

    return render(request, 'store/manage_orders.html', {
        'orders': orders
    })


# Update Order Status

@staff_member_required
def update_order_status(request, id):

    order = get_object_or_404(Order, id=id)

    if request.method == 'POST':

        new_status = request.POST.get('status')

        allowed_statuses = [
            'Pending',
            'Processing',
            'Shipped',
            'Delivered',
            'Cancelled'
        ]

        if new_status in allowed_statuses:

            order.status = new_status
            order.save()

            messages.success(
                request,
                'Order status updated successfully!'
            )

        else:
            messages.error(request, 'Invalid order status!')

    return redirect('manage_orders')

@staff_member_required
def admin_dashboard(request):

    User = get_user_model()

    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    total_users = User.objects.count()

    pending_orders = Order.objects.filter(
        status='Pending'
    ).count()

    delivered_orders = Order.objects.filter(
        status='Delivered'
    ).count()

    total_sales = Order.objects.exclude(
        status='Cancelled'
    ).aggregate(
        total=Sum('total_amount')
    )['total'] or 0

    recent_orders = Order.objects.order_by(
        '-created_at'
    )[:5]

    low_stock_products = Product.objects.filter(
        stock__lte=5
    ).order_by('stock')[:5]

    # Monthly Statistics

    monthly_stats = (
        Order.objects
        .exclude(status='Cancelled')
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(
            monthly_sales=Sum('total_amount'),
            monthly_orders=Count('id')
        )
        .order_by('month')
    )

    chart_labels = [
        item['month'].strftime('%b %Y')
        for item in monthly_stats
    ]

    sales_data = [
        float(item['monthly_sales'] or 0)
        for item in monthly_stats
    ]

    orders_data = [
        item['monthly_orders']
        for item in monthly_stats
    ]

    # Dashboard Context

    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'total_users': total_users,
        'total_sales': total_sales,
        'pending_orders': pending_orders,
        'delivered_orders': delivered_orders,
        'recent_orders': recent_orders,
        'low_stock_products': low_stock_products,
        'chart_labels': chart_labels,
        'sales_data': sales_data,
        'orders_data': orders_data,
    }

    return render(
        request,
        'store/admin_dashboard.html',
        context
    )
@staff_member_required
def manage_users(request):
    User = get_user_model()

    users = User.objects.all().order_by('-date_joined')

    context = {
        'users': users,
    }

    return render(request, 'store/manage_users.html', context)