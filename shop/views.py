from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product
from .forms import UserRegisterForm, UserLoginForm

def home(request):
    # Get featured products (latest 4 products with stock)
    featured_products = Product.objects.filter(stock__gt=0).order_by('-created_at')[:4]
    
    # Get total product count
    total_products = Product.objects.count()
    in_stock_count = Product.objects.filter(stock__gt=0).count()
    
    return render(request, 'shop/home.html', {
        'featured_products': featured_products,
        'total_products': total_products,
        'in_stock_count': in_stock_count,
    })

def products(request):
    # Get search query from request
    search_query = request.GET.get('search', '')
    
    # Get filter parameters
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    stock_filter = request.GET.get('stock', '')
    sort_by = request.GET.get('sort', '')
    
    # Start with all products
    products_list = Product.objects.all()
    
    # Apply search filter
    if search_query:
        products_list = products_list.filter(
            Q(name__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    # Apply price filters
    if min_price:
        try:
            products_list = products_list.filter(price__gte=float(min_price))
        except ValueError:
            pass
    
    if max_price:
        try:
            products_list = products_list.filter(price__lte=float(max_price))
        except ValueError:
            pass
    
    # Apply stock filter
    if stock_filter == 'in_stock':
        products_list = products_list.filter(stock__gt=0)
    elif stock_filter == 'out_of_stock':
        products_list = products_list.filter(stock=0)
    
    # Apply sorting
    if sort_by == 'price_low':
        products_list = products_list.order_by('price')
    elif sort_by == 'price_high':
        products_list = products_list.order_by('-price')
    elif sort_by == 'name':
        products_list = products_list.order_by('name')
    elif sort_by == 'newest':
        products_list = products_list.order_by('-created_at')
    
    # Implement pagination - 8 products per page
    paginator = Paginator(products_list, 8)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)
    
    return render(request, 'shop/products.html', {
        'products': products,
        'search_query': search_query,
        'min_price': min_price,
        'max_price': max_price,
        'stock_filter': stock_filter,
        'sort_by': sort_by,
    })

def product_detail(request, product_id):
    """Display detailed information about a single product."""
    product = get_object_or_404(Product, id=product_id)
    
    # Get cart to check current quantity
    cart = request.session.get('cart', {})
    cart_quantity = cart.get(str(product_id), 0)
    
    # Calculate remaining stock that can be added
    remaining_stock = product.stock - cart_quantity
    
    return render(request, 'shop/product_detail.html', {
        'product': product,
        'cart_quantity': cart_quantity,
        'remaining_stock': remaining_stock
    })

@login_required
def cart(request):
    # Get cart from session, default to empty dict
    cart = request.session.get('cart', {})
    
    # Build cart items with product details
    cart_items = []
    total = 0
    for product_id, quantity in cart.items():
        try:
            product = Product.objects.get(id=product_id)
            subtotal = product.price * quantity
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'subtotal': subtotal
            })
            total += subtotal
        except Product.DoesNotExist:
            pass
    
    return render(request, 'shop/cart.html', {
        'cart_items': cart_items,
        'total': total
    })

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    
    # Check if product is out of stock
    if product.stock == 0:
        messages.error(request, f'{product.name} is out of stock!')
        # Get the referring page
        referer = request.META.get('HTTP_REFERER')
        if referer and 'product' in referer:
            return redirect('product_detail', product_id=product_id)
        return redirect('products')
    
    # Initialize cart in session if it doesn't exist
    cart = request.session.get('cart', {})
    
    # Get current quantity in cart
    product_id_str = str(product_id)
    current_quantity = cart.get(product_id_str, 0)
    
    # Check if adding one more would exceed stock
    if current_quantity >= product.stock:
        messages.warning(request, f'Cannot add more {product.name}. Only {product.stock} available in stock!')
        # Get the referring page
        referer = request.META.get('HTTP_REFERER')
        if referer and 'product' in referer:
            return redirect('product_detail', product_id=product_id)
        # Return to referring URL with query parameters
        if referer:
            return redirect(referer)
        return redirect('products')
    
    # Add or increment product quantity
    if product_id_str in cart:
        cart[product_id_str] += 1
    else:
        cart[product_id_str] = 1
    
    # Save cart back to session
    request.session['cart'] = cart
    
    messages.success(request, f'{product.name} added to cart!')
    
    # Check if request came from product detail page
    referer = request.META.get('HTTP_REFERER')
    if referer and 'product/' in referer:
        return redirect('product_detail', product_id=product_id)
    
    # Return to referring URL (products page with pagination/search)
    if referer:
        return redirect(referer)
    
    return redirect('products')

@login_required
def increment_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        current_quantity = cart[product_id_str]
        
        # Check if incrementing would exceed stock
        if current_quantity >= product.stock:
            messages.warning(request, f'Cannot add more {product.name}. Only {product.stock} available in stock!')
        else:
            cart[product_id_str] += 1
            request.session['cart'] = cart
            messages.success(request, f'Increased {product.name} quantity!')
    
    return redirect('cart')

@login_required
def decrement_cart(request, product_id):
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        product = get_object_or_404(Product, id=product_id)
        
        if cart[product_id_str] > 1:
            cart[product_id_str] -= 1
            request.session['cart'] = cart
            messages.success(request, f'Decreased {product.name} quantity!')
        else:
            # If quantity is 1, remove the item
            del cart[product_id_str]
            request.session['cart'] = cart
            messages.success(request, f'{product.name} removed from cart!')
    
    return redirect('cart')

@login_required
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        product = get_object_or_404(Product, id=product_id)
        del cart[product_id_str]
        request.session['cart'] = cart
        messages.success(request, f'{product.name} removed from cart!')
    
    return redirect('cart')

@login_required
def profile(request):
    return render(request, 'shop/profile.html')

def user_register(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login')
    else:
        form = UserRegisterForm()
    
    return render(request, 'shop/register.html', {'form': form})

def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    
    return render(request, 'shop/login.html', {'form': form})

def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')
