import os
from flask import request, Blueprint, jsonify, render_template,flash, redirect, url_for, current_app, g
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename
from .models import Product, Order, Cancellation, Notification
from .utils import Pagination
from functools import wraps
from datetime import datetime, timedelta

# Create Blueprint
seller = Blueprint('seller', __name__)

# Configure upload folder
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Add this decorator to verify seller access
def seller_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not hasattr(g, 'is_seller') or not g.is_seller:
            flash('Seller access required', 'error')
            return redirect(url_for('views.home'))
        return f(*args, **kwargs)
    return decorated_function

# Add this before request handler
@seller.before_request
def check_seller_access():
    g.is_seller = False
    if current_user.is_authenticated:
        seller_info = current_user.get_seller_request_status()
        if seller_info and seller_info.get('approval_status') == 'Approved':
            g.is_seller = True
            g.shop_name = seller_info.get('shop_name')

@seller.route('/seller/<shop_name>')
@login_required
@seller_required
def seller_dashboard(shop_name):
    """Dashboard route showing overview of products and orders"""
    # Verify this seller owns this shop
    seller_info = current_user.get_seller_request_status()
    

    # Get page number from request
    page = request.args.get('page', 1, type=int)
    per_page = 10  # Items per page
    
    # Get all dashboard counts for this seller
    dashboard_counts = Product.get_dashboard_counts(seller_id=current_user.id)
    
    # Get all products for this seller
    all_products = Product.get_seller_products(seller_id=current_user.id)
    
    # Create pagination object
    products_pagination = Pagination(all_products, page, per_page)
    
    # Get orders by status for this seller
    pending_orders = Order.get_seller_orders_by_status(seller_id=current_user.id, status='Pending')
    to_ship_orders = Order.get_seller_orders_by_status(seller_id=current_user.id, status='To Ship')
    shipped_orders = Order.get_seller_orders_by_status(
        seller_id=current_user.id, 
        status=['Picked up by Courier', 'Arrived at Logistics Hub', 'For Delivery']
    )
    completed_orders = Order.get_seller_orders_by_status(seller_id=current_user.id, status='Completed')
        
    # Get page number from request for cancellations
    pending_cancellations_page = request.args.get('pending_cancellations_page', 1, type=int)
    completed_cancellations_page = request.args.get('completed_cancellations_page', 1, type=int)
    cancellations_per_page = 10  # Items per page for cancellations

    # Fetch pending cancellations
    cancellation_pending = Cancellation.get_seller_pending_cancellations(seller_id=current_user.id)
    completed_cancellations = Cancellation.get_seller_completed_cancellations(seller_id=current_user.id)

    # Create pagination objects for cancellations
    pending_cancellations_pagination = Pagination(cancellation_pending, pending_cancellations_page, cancellations_per_page)
    completed_cancellations_pagination = Pagination(completed_cancellations, completed_cancellations_page, cancellations_per_page)

    # Get notifications for the seller
    notifications = Notification.get_notifications(current_user.id, 'seller')
    
    return render_template('seller.html',
                         shop_name=seller_info.get('shop_name'),
                         products_pagination=products_pagination,
                         products=products_pagination.current_items,
                         orders=pending_orders,
                         toship=to_ship_orders,
                         shipped=shipped_orders,
                         completed=completed_orders,
                         cancellation_pending=pending_cancellations_pagination.current_items,
                         completed_cancellations=completed_cancellations_pagination.current_items,
                         pending_cancellations_pagination=pending_cancellations_pagination,
                         completed_cancellations_pagination=completed_cancellations_pagination,
                         total_products=dashboard_counts['total_products'],
                         pending_payments=dashboard_counts['pending_payments'],
                         total_toship=dashboard_counts['total_toship'],
                         total_shipped=dashboard_counts['total_shipped'],
                         total_completed=dashboard_counts['total_completed'],
                         notifications=notifications,
                         now=datetime.now,
                         timedelta=timedelta)

@seller.route('/weekly-sales', methods=['GET'])
@login_required
@seller_required
def get_weekly_sales():
    """Get weekly sales data for dashboard"""
    results = Order.get_weekly_sales(seller_id=current_user.id)
    
    # Get current and previous week sales from the first result
    current_week = results[0].get('current_week', 0) if results else 0
    previous_week = results[0].get('previous_week', 0) if results else 0
    
    # Format data for Chart.js
    sales_data = {
        "labels": [f"Week {row['week']}" for row in results] if results else [],
        "revenue": [float(row['weekly_sales']) for row in results] if results else [],
        "current_week": current_week,
        "previous_week": previous_week
    }
    
    print(f"Sales data being sent: {sales_data}")  # Debug print
    return jsonify(sales_data)

@seller.route('/add_product', methods=['POST'])
@login_required
@seller_required
def add_product():
    if request.method == 'POST':
        seller_info = current_user.get_seller_request_status()
        shop_name = seller_info.get('shop_name')
        
        # Format shop name for URL (replace spaces with hyphens and lowercase)
        formatted_shop_name = shop_name.replace(' ', '-').lower()

        brandname = request.form['brandname']
        product_name = request.form['name']
        category = request.form['category']
        current_price = float(request.form['price'])
        previous_price = float(request.form.get('previous_price', 0))
        in_stock = int(request.form['stocks'])
        description = request.form['description']

        # Handle file upload
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                filename = secure_filename(file.filename)
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                product_picture = filename
            else:
                product_picture = 'default.png'
        else:
            product_picture = 'default.png'

        # Collect dynamic specifications
        full_specs = {}
        for i in range(10):  # Max 10 specifications
            key = request.form.get(f'spec_key_{i}')
            value = request.form.get(f'spec_value_{i}')
            if key and value:
                full_specs[key] = value

        # Add the product
        product_id = Product.add_product(
            shop_name, brandname, product_name, category, current_price, previous_price,
            in_stock, product_picture, description, full_specs
        )

        if product_id:
            flash('Product added successfully!', 'success')
            return redirect(url_for('seller.seller_dashboard', shop_name=formatted_shop_name))
        else:
            flash('Error adding product.', 'error')
            return redirect(url_for('seller.seller_dashboard', shop_name=formatted_shop_name))

    # If we get here, something went wrong
    seller_info = current_user.get_seller_request_status()
    formatted_shop_name = seller_info.get('shop_name', '').replace(' ', '-').lower()
    return redirect(url_for('seller.seller_dashboard', shop_name=formatted_shop_name))

@seller.route('/seller-page/get_product/<int:id>')
@login_required
@seller_required
def get_product(id):
    """Get product details for editing"""
    try:
        if not id:
            return jsonify({'error': 'Invalid product ID'}), 400
            
        print(f"Fetching product ID: {id}")  # Debug log
        product_details = Product.get_product_details(id, seller_id=current_user.id)
        
        if product_details:
            print(f"Found product details: {product_details}")  # Debug log
            return jsonify(product_details)
            
        print("Product not found")  # Debug log
        return jsonify({'error': 'Product not found'}), 404
        
    except Exception as e:
        print(f"Error in get_product route: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@seller.route('/seller-page/update_product/<int:id>', methods=['POST'])
@login_required
@seller_required
def update_product(id):
    # Verify product belongs to seller
    seller_info = current_user.get_seller_request_status()
    data = request.json
    success = Product.update_product_details(id, data, seller_id=current_user.id)
    if success:
        return jsonify({'success': True})
    return jsonify({'success': False, 'error': 'Failed to update product'}), 500



@seller.route('/seller-page/archive_product/<int:id>', methods=['POST'])
@login_required
@seller_required
def archive_product(id):
    """Archive a product"""
    Product.archive_product(id, seller_id=current_user.id)
    return jsonify({'success': True})


# Change this route
@seller.route('/update_status/<int:order_id>', methods=['POST'])
@login_required
@seller_required
def update_status(order_id):
    """Update order status to 'To Ship'"""
    success = Order.update_status(order_id, 'To Ship', seller_id=current_user.id)
    if success:
        Order.create_status_notification(order_id, 'To Ship')
    return jsonify({'success': True})


@seller.route('/cancel_order/<int:order_id>', methods=['POST'])
@login_required
@seller_required
def cancel_order(order_id):
    """Cancel an order"""
    success = Order.update_status(order_id, 'Order Canceled', seller_id=current_user.id)
    if success:
        Order.create_status_notification(order_id, 'Order Canceled')
    return jsonify({'success': True})

# And this route
@seller.route('/seller-page/update_tracking/<int:order_id>', methods=['POST'])
@login_required
@seller_required
def update_tracking_status(order_id):
    """Update order tracking status"""
    try:
        new_status = request.json.get('status')
        success = Order.update_status(order_id, new_status, seller_id=current_user.id)
        if success:
            Order.create_status_notification(order_id, new_status)
            return jsonify({'success': True})
        return jsonify({'success': False, 'message': 'Failed to update order status'})
    except Exception as e:
        print(f"Error updating tracking status: {e}")
        return jsonify({'success': False, 'message': 'An error occurred'}), 500

# Make sure all other route names are unique
@seller.route('/mark_shipped/<int:order_id>', methods=['POST'])  # Changed from mark_as_shipped
@login_required
@seller_required
def mark_shipped(order_id):
    """Mark order as Picked up by Courier"""
    success = Order.update_status(order_id, 'Picked up by Courier', seller_id=current_user.id)
    if success:
        Order.create_status_notification(order_id, 'Picked up by Courier')
    return jsonify({'success': True})

@seller.route('/mark_completed/<int:order_id>', methods=['POST'])  # Changed from seller-page/mark_as_completed
@login_required
@seller_required
def mark_completed(order_id):
    try:
        success = Order.update_status(order_id, 'Completed', seller_id=current_user.id)
        if success:
            Order.create_status_notification(order_id, 'Completed')
            return jsonify({
                'success': True,
                'message': 'Order marked as completed successfully'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to mark order as completed'
            }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@seller.route('/seller-page/update_cancellation_status/<int:cancel_id>', methods=['POST'])
@login_required
@seller_required
def update_cancellation_status(cancel_id):
    """Update cancellation request status"""
    try:
        print(f"Attempting to update cancellation status for ID: {cancel_id}")
        success = Cancellation.update_status(cancel_id, 'Cancelled', current_user.id)
        if success:
            # Create notification for customer
            order_info = Order.get_order_info(cancel_id)
            if order_info:
                Notification.create_notification(
                    recipient_id=order_info['customer_id'],
                    recipient_type='customer',
                    notification_type='order_canceled',
                    message=f'Your cancellation request for Order #{order_info["order_id"]} has been approved.',
                    order_id=order_info['order_id']
                )
            return jsonify({'success': True})
        print("Failed to update cancellation status in database")
        return jsonify({'success': False, 'message': 'Failed to update cancellation status'})
    except Exception as e:
        print(f"Error in update_cancellation_status: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@seller.route('/decline_cancel_request/<int:cancel_id>', methods=['POST'])
@login_required
@seller_required
def decline_cancel_request(cancel_id):
    """Decline a cancellation request"""
    try:
        success = Cancellation.decline_cancellation(cancel_id)
        if success:
            # Create notification for customer
            order_info = Order.get_order_info(cancel_id)
            if order_info:
                Notification.create_notification(
                    recipient_id=order_info['customer_id'],
                    recipient_type='customer',
                    notification_type='cancellation_declined',
                    message=f'Your cancellation request for Order #{order_info["order_id"]} has been declined.',
                    order_id=order_info['order_id']
                )
            return jsonify({'success': True})
        return jsonify({'success': False, 'message': 'Failed to decline cancellation'})
    except Exception as e:
        print(f"Error in decline_cancel_request: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@seller.route('/decline_order_request/<int:order_id>', methods=['POST'])
@login_required
@seller_required
def decline_order_request(order_id):
    """Decline an order request"""
    # Move order to cancellation table
    order = Order.get_by_id(order_id)
    if order:
        Cancellation.create_from_order(order, 'Order Canceled', seller_id=current_user.id)
        Order.delete_order(order_id)
        return jsonify({'success': True})
    return jsonify({'success': False}), 404