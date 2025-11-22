from flask import Blueprint, render_template, request, redirect, url_for, flash, g, json, jsonify, current_app
from flask_login import login_required, current_user
from .models import Cart, Product, Order, Customer, OTP, Wishlist, Notification, Cancellation
from math import ceil
from werkzeug.security import check_password_hash
from flask_mail import Message
from . import mail
from .utils import Pagination
from datetime import datetime
from .models import get_db_connection
from .models import Comment
from werkzeug.utils import secure_filename
import os



views = Blueprint('views', __name__)

@views.before_request
def get_counts():
    g.cart_count = 0
    g.wishlist_count = 0
    g.notification_count = 0
    
    if current_user.is_authenticated:
        g.cart_count = Cart.get_cart_item_count(current_user.id)
        g.wishlist_count = Wishlist.get_wishlist_count(current_user.id)
        
        # Only get customer notifications count for the base template
        g.notification_count = Notification.get_unread_count(current_user.id, 'customer')

@views.before_request
def check_seller_status():
    g.is_seller = False
    if current_user.is_authenticated:
        seller_info = current_user.get_seller_request_status()
        if seller_info and seller_info.get('approval_status') == 'Approved':
            g.is_seller = True
            g.shop_name = seller_info.get('shop_name')

@views.route('/')
def home():
    get_counts()
    
    # Get products for each category
    sale_products = Product.get_products_by_type('sale')
    bestsellers = Product.get_products_by_type('bestsellers')
    new_items = Product.get_products_by_type('new')
    popular_items = Product.get_products_by_type('popular')
    
    return render_template('home.html',
                         sale_products=sale_products,
                         bestsellers=bestsellers,
                         new_items=new_items,
                         popular_items=popular_items)


@views.route('/search')
def search():
    query = request.args.get('q', '')
    page = request.args.get('page', 1, type=int)
    per_page = 12  # Number of items per page
    
    if query:
        products = Product.search_products(query)
        pagination = Pagination(products, page, per_page)
        products = pagination.current_items
    else:
        products = []
        pagination = Pagination([], page, per_page)
    
    return render_template('shop.html', 
                         products=products,
                         category_name='search',
                         pagination=pagination,
                         search_query=query)


@views.route('/shop')
def shop():
    page = request.args.get('page', 1, type=int)
    per_page = 6  # Number of products per page
    
    # Get all products
    all_products = Product.get_all_products()
    
    # Debug print
    print(f"Total products retrieved: {len(all_products)}")
    
    # Calculate pagination values
    total_products = len(all_products)
    total_pages = ceil(total_products / per_page) if total_products > 0 else 1
    
    # Calculate start and end indices for current page
    start_idx = (page - 1) * per_page
    end_idx = min(start_idx + per_page, total_products)
    
    # Get products for current page
    products = all_products[start_idx:end_idx]
    
    # Debug print
    print(f"Products for current page: {len(products)}")
    for product in products:
        print(f"Product details: {product}")
    
    # Create pagination info
    pagination = {
        'page': page,
        'per_page': per_page,
        'total_products': total_products,
        'total_pages': total_pages,
        'showing_start': start_idx + 1 if total_products > 0 else 0,
        'showing_end': end_idx,
        'has_prev': page > 1,
        'has_next': end_idx < total_products,
        'prev_num': page - 1,
        'next_num': page + 1
    }
    
    return render_template('shop.html',
                         products=products,
                         pagination=pagination,
                         Product=Product)

@views.route('/shop/category/<string:category_name>')
def shop_by_category(category_name):
    # Get page number from URL parameters (default to 1)
    page = request.args.get('page', 1, type=int)
    per_page = 6  # Products per page
    
    # Get products for the specific category
    all_products = Product.get_products_by_category(category_name)
    
    # Calculate pagination values
    total_products = len(all_products)  # Actual count of products
    total_pages = ceil(total_products / per_page)
    
    # Calculate start and end indices for slicing
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    
    # Slice products for current page
    products = all_products[start_idx:end_idx]
    
    # Create pagination info dictionary
    pagination = {
        'page': page,
        'per_page': per_page,
        'total_products': total_products,  # Pass the actual count
        'total_pages': total_pages,
        'showing_start': start_idx + 1,
        'showing_end': min(end_idx, total_products),
        'has_prev': page > 1,
        'has_next': end_idx < total_products,
        'prev_num': page - 1,
        'next_num': page + 1
    }
    
    return render_template('shop.html', 
                         products=products, 
                         pagination=pagination,
                         category_name=category_name,
                         Product=Product)

@views.route('/product/<string:product_name>', methods=['GET'])
def product(product_name):
    product_name = product_name.replace('-', ' ')
    product = Product.get_product_by_name(product_name)
    
    if product:
        # Get comments for the product
        comments = Comment.get_comments_for_product(product.id)
        
        # Convert product_picture string to list and strip whitespace
        if product.product_picture and ',' in product.product_picture:
            product.product_picture = [img.strip() for img in product.product_picture.split(',')]
        
        related_products = Product.get_products_by_category(product.category)
        related_products = [p for p in related_products if p.id != product.id]
        related_products = related_products[:3]
        
        return render_template('product.html', 
                             product=product,
                             related_products=related_products,
                             comments=comments)
    else:
        return redirect(url_for('views.shop'))
    


@views.route('/add-to-cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    quantity = request.form.get('quantity')
    if not quantity or int(quantity) <= 0:
        flash('Invalid quantity.', category='error')
        return redirect(request.form.get('next') or url_for('views.shop'))

    product = Product.get_product_by_id(product_id)
    if not product:
        flash('Product not found.', category='error')
        return redirect(url_for('views.shop'))

    # Check if adding this quantity would exceed available stock
    current_cart_quantity = Cart.get_item_quantity(current_user.id, product_id)
    total_quantity = current_cart_quantity + int(quantity)
    
    if total_quantity > product.in_stock:
        remaining_stock = product.in_stock - current_cart_quantity
        if remaining_stock <= 0:
            flash('This item is out of stock.', category='error')
        else:
            flash(f'Cannot add {quantity} items. Only {remaining_stock} items available.', category='error')
        return redirect(request.form.get('next') or url_for('views.shop'))

    Cart.add_to_cart(current_user.id, product_id, int(quantity))
    flash(f'{quantity} item(s) added to cart successfully!', category='success')
    return redirect(request.form.get('next') or url_for('views.shop'))

@views.route('/shopping-cart')
@login_required
def shopcart():
    cart_items = Cart.get_cart_items(current_user.id)
    total_price = sum(item['current_price'] * item['quantity'] for item in cart_items)
    return render_template('shoppingcart.html', cart_items=cart_items, total_price=total_price)

@views.route('/update-cart/<int:product_id>', methods=['POST'])
@login_required
def update_cart(product_id):
    action = request.form.get('action')
    product = Product.get_product_by_id(product_id)
    
    if not product:
        flash('Product not found.', category='error')
        return redirect(url_for('views.shopcart'))

    current_quantity = Cart.get_item_quantity(current_user.id, product_id)
    
    if action == 'increase':
        if current_quantity >= product.in_stock:
            flash('Cannot add more items. Maximum stock reached.', category='error')
            return redirect(url_for('views.shopcart'))
        Cart.update_quantity(current_user.id, product_id, increase=True)
    elif action == 'decrease':
        Cart.update_quantity(current_user.id, product_id, increase=False)

    return redirect(url_for('views.shopcart'))

@views.route('/remove-from-cart/<int:product_id>', methods=['POST'])
@login_required
def remove_from_cart(product_id):
    Cart.remove_from_cart(current_user.id, product_id)
    return redirect(url_for('views.shopcart'))

@views.route('/billing', methods=['GET'])
@login_required
def billing():
    cart_items = Cart.get_cart_items(current_user.id)
    if not cart_items:
        flash('Your cart is empty.', category='error')
        return redirect(url_for('views.shopcart'))
    total_price = sum(item['current_price'] * item['quantity'] for item in cart_items)
    saved_address = current_user.get_billing_address()
    return render_template('billing.html', cart_items=cart_items, total_price=total_price,  saved_address=saved_address)

@views.route('/place-order', methods=['POST'])
@login_required
def place_order():
    try:
        cart_items = Cart.get_cart_items(current_user.id)
        if not cart_items:
            flash('Your cart is empty.', category='error')
            return redirect(url_for('views.shopcart'))

        # Verify stock availability before processing order
        for item in cart_items:
            product = Product.get_product_by_id(item['product_link'])
            if not product:
                flash(f'Product {item["product_name"]} not found.', category='error')
                return redirect(url_for('views.shopcart'))
            
            if product.in_stock < item['quantity']:
                flash(f'Sorry, only {product.in_stock} units available for {item["product_name"]}.', category='error')
                return redirect(url_for('views.shopcart'))

        total_price = sum(item['current_price'] * item['quantity'] for item in cart_items)

        use_saved_address = request.form.get('use_saved_address')
        save_address = request.form.get('save_address')
        
        if use_saved_address:
            shipping_details = current_user.get_billing_address()
            if not shipping_details:
                flash('No saved address found.', category='error')
                return redirect(url_for('views.billing'))
        else:
            shipping_details = {
                'first_name': request.form.get('first_name'),
                'last_name': request.form.get('last_name'),
                'province': request.form.get('province'),
                'city': request.form.get('city'),
                'postcode': request.form.get('postcode'),
                'barangay': request.form.get('barangay'),
                'street': request.form.get('street'),
                'phone': request.form.get('phone'),
                'email': request.form.get('email'),
            }

        if save_address:
            current_user.save_billing_address(shipping_details)

        payment_method = request.form.get('payment_method')

        # Process each item in the cart
        order_success = True
        processed_items = []
        order_ids = []  # Add this to store order IDs

        for item in cart_items:
            product_id = item['product_link']
            quantity = item['quantity']
            price = item['current_price']
            
            # Try to update stock first
            if not Product.update_stock(product_id, quantity):
                # Rollback previous updates if any
                for processed_item in processed_items:
                    Product.update_stock(processed_item['product_id'], -processed_item['quantity'])
                flash(f'Sorry, {item["product_name"]} is no longer available in the requested quantity.', category='error')
                return redirect(url_for('views.shopcart'))
            
            # Create the order and capture the order_id
            order_id = Order.create_order(
                customer_id=current_user.id,
                product_id=product_id,
                quantity=quantity,
                price=price,
                payment_method=payment_method,
                shipping_details=shipping_details
            )
            
            if not order_id:
                # Rollback stock update
                Product.update_stock(product_id, -quantity)
                order_success = False
                break
                
            processed_items.append({
                'product_id': product_id,
                'quantity': quantity
            })
            order_ids.append(order_id)  # Store the order ID

        if order_success:
            # Create notifications for each order
            for order_id in order_ids:
                Order.create_order_notifications(order_id)
            
            # Clear cart and remove items from wishlist
            for item in cart_items:
                Cart.remove_from_cart(current_user.id, item['product_link'])
                Wishlist.remove_from_wishlist(current_user.id, item['product_link'])
                
            flash('Your order has been placed successfully!', category='success')
            return redirect(url_for('views.home'))
        else:
            # Rollback all stock updates
            for processed_item in processed_items:
                Product.update_stock(processed_item['product_id'], -processed_item['quantity'])
            flash('There was an error processing your order. Please try again.', category='error')
            return redirect(url_for('views.shopcart'))

    except Exception as e:
        print(f"Error placing order: {str(e)}")
        # Rollback any processed items if there was an error
        if 'processed_items' in locals():
            for processed_item in processed_items:
                Product.update_stock(processed_item['product_id'], -processed_item['quantity'])
        flash('There was an error processing your order. Please try again.', category='error')
        return redirect(url_for('views.shopcart'))
    
@views.route('/wishlist')
@login_required
def wishlist():
    wishlist_items = Wishlist.get_wishlist_items(current_user.id)
    return render_template('wishlist.html', wishlist_items=wishlist_items)

@views.route('/add-to-wishlist/<int:product_id>', methods=['POST'])
@login_required
def add_to_wishlist(product_id):
    if Wishlist.add_to_wishlist(current_user.id, product_id):
        flash('Item added to wishlist!', category='success')
    else:
        flash('Item already in wishlist!', category='info')
    return redirect(request.referrer or url_for('views.shop'))

@views.route('/remove-from-wishlist/<int:product_id>', methods=['POST'])
@login_required
def remove_from_wishlist(product_id):
    Wishlist.remove_from_wishlist(current_user.id, product_id)
    flash('Item removed from wishlist!', category='success')
    return redirect(url_for('views.wishlist'))

@views.route('/my-account/edit-account', methods=['GET', 'POST'])
@login_required
def account_details():
    if request.method == 'POST':
        current_password = request.form.get('currentPassword')
        new_password = request.form.get('newPassword')
        confirm_password = request.form.get('confirmPassword')
        
        # Validate the form data
        if not current_password or not new_password or not confirm_password:
            flash('Please fill in all password fields', 'error')
            return redirect(url_for('views.account_details'))
            
        if new_password != confirm_password:
            flash('New passwords do not match', 'error')
            return redirect(url_for('views.account_details'))
            
        # Verify current password
        if not Customer.verify_password(current_user.password_hash, current_password):
            flash('Current password is incorrect', 'error')
            return redirect(url_for('views.account_details'))
            
        # Update password
        current_user.update_password(new_password)
        flash('Password updated successfully', 'success')
        return redirect(url_for('views.account_details'))
    
    profile_image = current_user.get_profile_image()
    return render_template('accountsettings.html', 
                           active_tab='account-details',
                           profile_image=profile_image)

@views.route('/my-account/billing-address')
@login_required
def billing_address():
    billing_address = current_user.get_billing_address()
    return render_template('accountsettings.html', active_tab='billing-address', billing_address=billing_address)

@views.route('/save-billing-address', methods=['POST'])
@login_required
def save_billing_address():
    try:
        billing_address = {
            'email': request.form.get('email'),
            'phone': request.form.get('phone'),
            'first_name': request.form.get('first_name'),
            'last_name': request.form.get('last_name'),
            'street': request.form.get('street'),
            'province': request.form.get('province'),
            'city': request.form.get('city'),
            'barangay': request.form.get('barangay'),
            'postcode': request.form.get('postcode')
        }

        action = request.form.get('action')

        if current_user.save_billing_address(billing_address):
            return jsonify({
                'success': True, 
                'message': 'Billing address saved successfully'
            })
        else:
            return jsonify({
                'success': False, 
                'message': 'Failed to save billing address'
            })

    except Exception as e:
        print(f"Error saving billing address: {e}")
        return jsonify({
            'success': False, 
            'message': str(e)
        }), 500

@views.route('/update-billing-address', methods=['POST'])
@login_required
def update_billing_address():
    try:
        billing_address = {
            'email': request.form.get('email'),
            'phone': request.form.get('phone'),
            'first_name': request.form.get('first_name'),
            'last_name': request.form.get('last_name'),
            'street': request.form.get('street'),
            'province': request.form.get('province'),
            'city': request.form.get('city'),
            'barangay': request.form.get('barangay'),
            'postcode': request.form.get('postcode')
        }

        if current_user.save_billing_address(billing_address):
            return jsonify({
                'success': True, 
                'message': 'Billing address updated successfully'
            })
        else:
            return jsonify({
                'success': False, 
                'message': 'Failed to update billing address'
            })

    except Exception as e:
        print(f"Error updating billing address: {e}")
        return jsonify({
            'success': False, 
            'message': str(e)
        }), 500

@views.route('/my-account/orders/', defaults={'order_id': None, 'product_name': None})
@views.route('/my-account/orders/<int:order_id>/<product_name>')
@login_required
def order_history(order_id, product_name):
    # Get all orders for the current user
    orders = Order.get_orders(current_user.id)
    
    # If specific order is requested
    if order_id:
        specific_order = Order.get_order_by_id(order_id)
        if not specific_order or specific_order['customer_link'] != current_user.id:
            flash('Order not found', 'error')
            return redirect(url_for('views.order_history'))
    
    # Get product details for each order
    order_details = []
    for order in orders:
        product = Product.get_product_by_id(order['product_link'])
        if product:
            order_info = {
                'order_id': order['order_id'],
                'product_id': product.id,
                'product_name': product.product_name,
                'product_picture': product.product_picture.split(',')[0] if product.product_picture else '',
                'brandname': product.brandname,
                'place_order_date': order['placed_order_date'],
                'order_accepted_date': order['order_accepted_date'],
                'order_picked_up_by_courier_date': order['order_picked_up_by_courier_date'],
                'order_arrived_at_logistics_date': order['order_arrived_at_logistics_date'],
                'order_fordelivery_date': order['order_fordelivery_date'],
                'quantity': order['quantity'],
                'price': order['price'],
                'total': order['price'] * order['quantity'],
                'status': order['status'],
                'shipping_details': json.loads(order['shipping_details']) if order['shipping_details'] else {},
                'payment_method': order['payment_method']
            }
            order_details.append(order_info)

    context = {
        'orders': order_details,
        'active_tab': 'order-history',
        'specific_order_id': order_id,
        'specific_product_name': product_name
    }

    return render_template('accountsettings.html', **context)

@views.route('/my-account/become-a-seller', methods=['GET', 'POST'])
@login_required
def become_seller():
    if request.method == 'POST':
        data = request.get_json()
        action = data.get('action')
            
        if action == 'send_otp':
            try:
                email = data.get('email')
                # Generate and save OTP
                otp = OTP.generate_otp()
                
                if OTP.save_otp(email, otp, purpose='seller_registration'):
                    # Create email message
                    msg = Message(
                        subject='LeanTech Seller Registration - OTP Verification',
                        recipients=[email],
                        html=f"""
                        <html>
                            <body>
                                <h2>LeanTech OTP Verification</h2>
                                <p>Your OTP for Seller Registration is: <strong>{otp}</strong></p>
                                <p>This OTP will expire in 10 minutes.</p>
                                <p>If you didn't request this OTP, please ignore this email.</p>
                                <br>
                                <p>Best regards,</p>
                                <p>LeanTech Support Team</p>
                            </body>
                        </html>
                        """
                    )
                    
                    # Send email
                    mail.send(msg)
                    
                    return jsonify({
                        'success': True, 
                        'message': 'OTP sent successfully to your email'
                    })
                else:
                    return jsonify({
                        'success': False, 
                        'message': 'Failed to generate OTP'
                    })
                    
            except Exception as e:
                print(f"Error sending OTP: {e}")
                # If email fails, delete the saved OTP
                if 'otp' in locals():
                    OTP.mark_otp_used(email, purpose='seller_registration')
                return jsonify({
                    'success': False, 
                    'message': 'Failed to send OTP email. Please try again.'
                })
        
        elif action == 'verify_otp':
            email = data.get('email')
            otp = data.get('otp')
            
            # Verify OTP
            if OTP.verify_otp(email, otp, purpose='seller_registration'):
                return jsonify({
                    'success': True, 
                    'message': 'OTP verified successfully'
                })
            return jsonify({
                'success': False, 
                'message': 'Invalid or expired OTP'
            })
        
        elif action == 'register_seller':
            # Final verification of OTP
            email = data.get('email')
            otp = data.get('otp')
            password = data.get('password')
            
            if not OTP.verify_otp(email, otp, purpose='seller_registration'):
                return jsonify({
                    'success': False, 
                    'message': 'OTP verification failed'
                })
            
            # Proceed with seller registration
            try:
                # Extract address details
                address_data = data.get('address', {})
                
                # Prepare seller registration data
                seller_data = {
                    'shop_name': data.get('shop_name'),
                    'first_name': data.get('first_name'),
                    'last_name': data.get('last_name'),
                    'email': email,
                    'phone': data.get('phone'),
                    'province': address_data.get('province'),
                    'city': address_data.get('city'),
                    'postcode': address_data.get('postcode'),
                    'barangay': address_data.get('barangay'),
                    'street': address_data.get('street'),
                    'password':data.get('password'),
                    'logo_path': data.get('logo')  # Handle logo upload
                }
                
                # Call seller registration method
                result = current_user.register_as_seller(**seller_data)
                
                if result:
                    # Mark OTP as used
                    OTP.mark_otp_used(email, purpose='seller_registration')
                    
                    return jsonify({
                        'success': True, 
                        'message': 'Seller registration request submitted successfully. Pending admin approval.'
                    })
                else:
                    return jsonify({
                        'success': False, 
                        'message': 'Failed to submit seller registration request'
                    })
            
            except Exception as e:
                return jsonify({
                    'success': False, 
                    'message': str(e)
                }), 400
        
        # Optional: Add a method to check seller request status
        elif action == 'check_seller_status':
            try:
                seller_status = current_user.get_seller_request_status()
                if seller_status:
                    return jsonify({
                        'success': True,
                        'status': seller_status['approval_status'],
                        'shop_name': seller_status['shop_name']
                    })
                return jsonify({
                    'success': False,
                    'message': 'No seller request found'
                })
            except Exception as e:
                return jsonify({
                    'success': False,
                    'message': str(e)
                })
    
        elif action == 'verify_seller_password':
            try:
                password = data.get('password')
                seller_info = current_user.get_seller_request_status()
                
                # Debug prints
                print(f"Attempting to verify password")
                print(f"Received password: {password}")
                print(f"Seller info: {seller_info}")
                
                if seller_info and seller_info.get('password_hash'):
                    stored_hash = seller_info['password_hash']
                    print(f"Stored hash: {stored_hash}")
                    
                    # Verify using check_password_hash
                    is_valid = check_password_hash(stored_hash, password)
                    print(f"Password verification result: {is_valid}")
                    
                    if is_valid:
                        return jsonify({
                            'success': True,
                            'message': 'Password verified',
                            'shop_name': seller_info['shop_name']
                        })
                    else:
                        return jsonify({
                            'success': False,
                            'message': 'Incorrect password'
                        })
                else:
                    return jsonify({
                        'success': False,
                        'message': 'Seller account not found or no password hash stored'
                    })
            except Exception as e:
                print(f"Error during password verification: {e}")
                return jsonify({
                    'success': False,
                    'message': str(e)
                })
    # GET request handling
    # Check if user has a pending or existing seller request
    seller_status = current_user.get_seller_request_status()
    
    return render_template('accountsettings.html', active_tab='become-seller', seller_status=seller_status)

@views.route('/about')
def about():
    return render_template('about.html')

@views.route('/contact')
def contact():
    return render_template('contact.html')

@views.app_template_filter('format_price')
def format_price(price):
    """Format price with commas for thousands"""
    try:
        return "{:,.2f}".format(float(price))
    except (ValueError, TypeError):
        return price

@views.route('/get-notifications')
@login_required
def get_notifications():
    try:
        context = request.args.get('context', 'customer')
        
        # Get notifications based on context
        if context == 'seller':
            # Verify seller status
            seller_info = current_user.get_seller_request_status()
            if not seller_info or seller_info.get('approval_status') != 'Approved':
                return jsonify({
                    'success': False,
                    'error': 'Unauthorized seller access'
                }), 403
            
            notifications = Notification.get_notifications(current_user.id, 'seller')
        else:
            # Get customer notifications
            notifications = Notification.get_notifications(current_user.id, 'customer')
        
        return jsonify({
            'success': True,
            'notifications': notifications
        })
    except Exception as e:
        print(f"Error fetching notifications: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@views.route('/mark-notification-read/<int:notification_id>', methods=['POST'])
@login_required
def mark_notification_read(notification_id):
    success = Notification.mark_as_read(notification_id)
    return jsonify({'success': success})

@views.app_template_filter('timeago')
def timeago(date):
    """Convert datetime to "time ago" text"""
    if not date:
        return ''
    
    if isinstance(date, str):
        try:
            date = datetime.strptime(date, '%Y-%m-%d %H:%M:%S')
        except ValueError:
            return date
    
    now = datetime.now()
    diff = now - date
    
    seconds = diff.total_seconds()
    minutes = seconds // 60
    hours = minutes // 60
    days = diff.days
    
    if days > 7:
        return date.strftime('%Y-%m-%d %H:%M')
    elif days > 0:
        return f'{days} days ago'
    elif hours > 0:
        return f'{int(hours)} hours ago'
    elif minutes > 0:
        return f'{int(minutes)} minutes ago'
    else:
        return 'just now'

@views.route('/mark-all-notifications-read', methods=['POST'])
@login_required
def mark_all_notifications_read():
    try:
        # Determine if the user is a seller
        is_seller = hasattr(current_user, 'shop_name')
        recipient_type = 'seller' if is_seller else 'customer'
        
        # Mark all notifications as read
        success = Notification.mark_all_as_read(
            recipient_id=current_user.id,
            recipient_type=recipient_type
        )
        
        if success:
            return jsonify({'status': 'success'}), 200
        return jsonify({'status': 'error', 'message': 'Failed to mark notifications as read'}), 500
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@views.context_processor
def inject_random_products():
    """This will make random_products available to all templates"""
    return {'random_products': Product.get_random_products(3)}

@views.route('/get-badge-counts')
def get_badge_counts():
    if current_user.is_authenticated:
        try:
            notifications = Notification.get_unread_count(current_user.id, 'customer')
            wishlist = Wishlist.get_wishlist_count(current_user.id)
            cart = Cart.get_cart_item_count(current_user.id)

            return jsonify({
                'notifications': notifications,
                'wishlist': wishlist,
                'cart': cart
            })
        except Exception as e:
            print(f"Error fetching badge counts: {e}")
            return jsonify({'notifications': 0, 'wishlist': 0, 'cart': 0})
    return jsonify({'notifications': 0, 'wishlist': 0, 'cart': 0})


@views.route('/cancel_order/<int:order_id>', methods=['POST'])
@login_required
def cancel_order(order_id):
    try:
        data = request.get_json()
        reason = data.get('reason')
        
        # Remove the keyword argument and pass parameters in order
        success = Order.create_cancellation_request(order_id, current_user.id, reason)
        
        if success:
            return jsonify({'success': True})
        return jsonify({'success': False, 'message': 'Failed to cancel order'}), 400
        
    except Exception as e:
        print(f"Error in cancel_order: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# Add this new route to get chat users
@views.route('/get_chat_users')
@login_required
def get_chat_users():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Get both sellers and buyers
        cursor.execute("""
            SELECT 
                c.id,
                c.username,
                c.email,
                CASE 
                    WHEN s.shop_name IS NOT NULL THEN s.shop_name
                    ELSE c.username
                END as display_name,
                CASE 
                    WHEN s.shop_name IS NOT NULL THEN 'seller'
                    ELSE 'buyer'
                END as user_type
            FROM customer c
            LEFT JOIN seller s ON c.id = s.customer_id 
                AND s.approval_status = 'Approved'
            WHERE c.id != %s
            ORDER BY user_type DESC, display_name
        """, (current_user.id,))
        users = cursor.fetchall()
        return jsonify({'success': True, 'users': users})
    except Exception as e:
        print(f"Error: {e}")  # For debugging
        return jsonify({'success': False, 'error': str(e)})
    finally:
        cursor.close()
        conn.close()

@views.route('/send_message', methods=['POST'])
@login_required
def send_message():
    data = request.get_json()
    receiver_id = data.get('receiver_id')
    message = data.get('message')
    
    if not receiver_id or not message:
        return jsonify({'success': False, 'error': 'Missing data'})
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO messages (sender_id, receiver_id, content, timestamp)
            VALUES (%s, %s, %s, NOW())
        """, (current_user.id, receiver_id, message))
        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        print(f"Error: {e}")  # For debugging
        return jsonify({'success': False, 'error': str(e)})
    finally:
        cursor.close()
        conn.close()

@views.route('/get_messages/<int:other_user_id>')
@login_required
def get_messages(other_user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT 
                m.*,
                c1.username as sender_name,
                c2.username as receiver_name
            FROM messages m
            JOIN customer c1 ON m.sender_id = c1.id
            JOIN customer c2 ON m.receiver_id = c2.id
            WHERE (m.sender_id = %s AND m.receiver_id = %s)
            OR (m.sender_id = %s AND m.receiver_id = %s)
            ORDER BY m.timestamp ASC
        """, (current_user.id, other_user_id, other_user_id, current_user.id))
        messages = cursor.fetchall()
        return jsonify({'success': True, 'messages': messages})
    except Exception as e:
        print(f"Error: {e}")  # For debugging
        return jsonify({'success': False, 'error': str(e)})
    finally:
        cursor.close()
        conn.close()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@views.route('/add_comment/<int:product_id>', methods=['POST'])
@login_required
def add_comment(product_id):
    try:
        text = request.form.get('comment_text')
        rating = request.form.get('rating')
        
        # Handle image uploads
        uploaded_images = []
        files = request.files.getlist('review_images[]')  # Get all files
        
        print(f"Number of files received: {len(files)}")  # Debug print
        
        if files:
            # Create upload directory if it doesn't exist
            upload_dir = os.path.join(current_app.root_path, 'static', 'uploads', 'comments')
            os.makedirs(upload_dir, exist_ok=True)
            
            for file in files:
                if file and allowed_file(file.filename):
                    # Create unique filename
                    filename = f"comment_{current_user.id}_{int(datetime.now().timestamp())}_{secure_filename(file.filename)}"
                    file_path = os.path.join(upload_dir, filename)
                    
                    # Save the file
                    file.save(file_path)
                    
                    # Store the relative path
                    relative_path = f'uploads/comments/{filename}'
                    uploaded_images.append(relative_path)
                    
                    print(f"Saved image: {relative_path}")  # Debug print
        
        # Join all image paths with comma
        images_string = ','.join(uploaded_images) if uploaded_images else None
        print(f"Final images string: {images_string}")  # Debug print
        
        # Add comment to database
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO comments (customer_id, product_id, text, rating, images, created_at)
                VALUES (%s, %s, %s, %s, %s, NOW())
            """, (current_user.id, product_id, text, rating, images_string))
            conn.commit()
            
            flash('Comment added successfully!', 'success')
        except Exception as e:
            conn.rollback()
            print(f"Database error: {e}")
            flash('Error saving comment to database.', 'error')
        finally:
            cursor.close()
            conn.close()
            
        return redirect(url_for('views.product', product_name=Product.get_product_by_id(product_id).product_name.replace(' ', '-')))
            
    except Exception as e:
        print(f"Error adding comment: {e}")
        flash('An error occurred while processing your comment.', 'error')
        return redirect(url_for('views.product', product_name=Product.get_product_by_id(product_id).product_name.replace(' ', '-')))

def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@views.route('/upload-profile-image', methods=['POST'])
@login_required
def upload_profile_image():
    if 'file' not in request.files:
        flash('No file part', 'error')
        return redirect(url_for('views.account_details'))

    file = request.files['file']
    if file.filename == '':
        flash('No selected file', 'error')
        return redirect(url_for('views.account_details'))

    if file:
        filename = secure_filename(file.filename)
        # Create the upload directory if it doesn't exist
        upload_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads', 'profile_image')
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save the file
        file_path = os.path.join(upload_dir, filename)
        file.save(file_path)

        # Update the database with the new file path
        current_user.update_profile_image(filename)
        flash('Profile image updated successfully', 'success')
        return redirect(url_for('views.account_details'))

@views.context_processor
def utility_processor():
    def get_latest_comments():
        return Comment.get_latest_comments()
    return dict(get_latest_comments=get_latest_comments)