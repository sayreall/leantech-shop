from flask import Blueprint, request, flash, redirect, session, render_template, url_for, jsonify, current_app
import mysql.connector
from mysql.connector import Error
from .models import Product, Cart, Order, Customer, Admin, VisitorLog
from werkzeug.security import check_password_hash
from datetime import datetime
import json

admin = Blueprint('admin', __name__)

def init_app(app):
    # Register custom template functions
    app.jinja_env.globals.update(is_list=lambda x: isinstance(x, list))

def get_db_connection():
    print("Attempting to connect to the database...")  # Debugging line
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='leantech'
    )

@admin.route('/admin')
def index():

   
    ''' if not session.get('admin_logged_in'):
        flash('You must be logged in to access this page.', 'error')
        return redirect(url_for('admin.admin_login'))  # Redirect to login page if not logged in'''
    
    products = Product.get_all_products()    
    users = Customer.get_all_customers()
    top_selling_products = Product.get_top_selling_products()

    # Get statistics
    total_revenue = Order.get_total_revenue()
    revenue_change = Order.get_revenue_change()
    commission_stats = Order.get_commission_stats()
    total_products = len(products)
    visitor_stats = VisitorLog.get_visitor_stats()
    
    # Calculate product count change
    # You might want to store this in the database for accurate tracking
    product_change = 0  # Placeholder
    
    # Print statement to confirm route is accessed
    print("Admin home page accessed.")

    # Add this query to fetch orders with related data
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT 
            o.order_id,
            o.quantity,
            o.price,
            o.status,
            o.payment_method,
            p.product_name,
            c.username as customer_name,
            p.shop_name
        FROM `order` o
        JOIN product p ON o.product_link = p.id
        JOIN customer c ON o.customer_link = c.id
        ORDER BY o.order_id DESC
    """)
    
    orders = cursor.fetchall()
    cursor.close()
    connection.close()
    
    # Add this to fetch seller data
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    cursor.execute("""
        SELECT s.*, c.username, c.email,
               s.shop_address as address
        FROM seller s
        JOIN customer c ON s.customer_id = c.id
        ORDER BY s.registration_date DESC
    """)
    
    sellers = cursor.fetchall()
    
    # Parse the JSON address for each seller
    for seller in sellers:
        if seller['address']:
            try:
                seller['address'] = json.loads(seller['address'])
            except:
                seller['address'] = {}
        else:
            seller['address'] = {}
    
    cursor.close()
    connection.close()
    
    return render_template('admin.html', 
                         users=users, 
                         products=products, 
                         orders=orders, 
                         sellers=sellers, 
                         top_selling_products=top_selling_products,
                         total_revenue=total_revenue,
                         revenue_change=revenue_change,
                         commission_stats=commission_stats,
                         total_products=total_products,
                         product_change=product_change,
                         visitor_stats=visitor_stats)

@admin.route('/weekly-sales', methods=['GET'])
def get_weekly_sales():
    """Get weekly sales data for dashboard"""
    results = Order.get_weekly_sales()
    
    # Format data for Chart.js
    sales_data = {
        "labels": [f"Week {row['week']}" for row in results],
        "revenue": [float(row['weekly_sales']) for row in results],     
    }
    return jsonify(sales_data)

@admin.route('/sales-by-category', methods=['GET'])
def sales_by_category():
    """Get sales data grouped by category for the dashboard."""
    results = Order.get_all_sales_by_category()
    return jsonify(results)

'''@admin.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        user = request.form['user']
        password = request.form['password']
        
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            # Query admin user with provided username
            cursor.execute(''' '''SELECT id, user, password FROM admin WHERE user = %s''' ''', (user,))
            admin = cursor.fetchone()

            if not admin:
                flash('Invalid username or password.', 'error')
                return render_template('admin_login.html')
            
            # Verify if password matches using the verify_password method
            if Admin.verify_password(admin['password'], password):
                # Set session variables
                session['admin_logged_in'] = True
                session['admin_id'] = admin['id']
                session['admin_name'] = admin['user']
                flash('Welcome back, ' + admin['user'], 'success')
                return redirect(url_for('admin.index'))
            else:
                flash('Invalid username or password.', 'error')
                return render_template('admin_login.html')
                
        except Error as e:
            flash('An error occurred. Please try again.', 'error')
            print(f"Database error: {e}")
            return render_template('admin_login.html')
        finally:
            cursor.close()
            connection.close()
    
    return render_template('admin_login.html')'''

@admin.route('/api/weekly-sales', methods=['GET'])
def api_weekly_sales():
    """Get weekly sales data for dashboard"""
    results = Order.get_weekly_sales()
    
    # Format data for Chart.js
    sales_data = {
        "labels": [f"Week {row['week']}" for row in results],
        "revenue": [float(row['weekly_sales']) for row in results],     
    }
    return jsonify(sales_data)

@admin.route('/api/sales-by-category', methods=['GET'])
def api_sales_by_category():
    """Get sales data grouped by category for the dashboard."""
    results = Order.get_sales_by_category()
    
    # Format the results for the chart
    sales_data = {
        "labels": [row['category'] for row in results],
        "data": [row['total_sales'] for row in results]
    }
    
    return jsonify(sales_data)

@admin.route('/admin/ban_user/<int:user_id>', methods=['POST'])
def ban_user(user_id):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Update the banned status of the user
        cursor.execute("UPDATE customer SET banned = 1 WHERE id = %s", (user_id,))
        connection.commit()
        flash('User has been banned successfully.', 'success')
    except Error as e:
        flash('An error occurred while banning the user.', 'error')
        print(f"Database error: {e}")
    finally:
        cursor.close()
        connection.close()
    
    return redirect(url_for('admin.index'))

@admin.route('/admin/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("DELETE FROM cart WHERE customer_link = %s", (user_id,))
        cursor.execute("DELETE FROM `order` WHERE customer_link = %s", (user_id,))
        cursor.execute("DELETE FROM seller WHERE customer_link = %s", (user_id,))
        cursor.execute("DELETE FROM customer WHERE id = %s", (user_id,))

        connection.commit()

        flash('User has been deleted successfully.', 'success')
    except Error as e:
        flash('An error occurred while deleting the user.', 'error')
        print(f"Database error: {e}")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('admin.index'))

@admin.route('/api/sales-by-timeframe/<string:timeframe>')
def api_sales_by_timeframe(timeframe):
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    try:
        if timeframe == 'custom' and start_date and end_date:
            results = Order.get_sales_by_date_range(start_date, end_date)
        elif timeframe == 'weekly':
            results = Order.get_weekly_sales()
        elif timeframe == 'monthly':
            results = Order.get_monthly_sales()
        elif timeframe == 'yearly':
            results = Order.get_annual_sales()
        else:  # 'all'
            results = Order.get_all_sales()

        if not results:
            return jsonify({
                'revenue': [],
                'labels': [],
                'message': 'No data available for the selected period'
            })

        # Format the response data
        revenue = [float(row['daily_sales'] if 'daily_sales' in row else 
                        row['weekly_sales'] if 'weekly_sales' in row else 
                        row['monthly_sales'] if 'monthly_sales' in row else 
                        row['yearly_sales']) for row in results]
        
        labels = [row['date'].strftime('%Y-%m-%d') if 'date' in row else 
                 f"Week {row['week']}" if 'week' in row else 
                 row['month'] if 'month' in row else 
                 str(row['year']) for row in results]

        return jsonify({
            'revenue': revenue,
            'labels': labels
        })

    except Exception as e:
        print(f"Error in api_sales_by_timeframe: {e}")
        return jsonify({
            'error': 'An error occurred while fetching sales data',
            'revenue': [],
            'labels': []
        }), 500

@admin.route('/api/categories-by-timeframe/<string:timeframe>', methods=['GET'])
def api_categories_by_timeframe(timeframe):
    """Get sales data grouped by category based on the selected timeframe."""
    if timeframe == 'all':
        results = Order.get_all_sales_by_category()
    elif timeframe == 'weekly':
        results = Order.get_weekly_sales_by_category()
    elif timeframe == 'monthly':
        results = Order.get_monthly_sales_by_category()
    elif timeframe == 'yearly':
        results = Order.get_yearly_sales_by_category()
    else:
        return jsonify({"error": "Invalid timeframe"}), 400

    # Print the results for debugging
    print("Sales Category Data Results:", results)

    # Format the results for the chart
    categories_data = {
        "labels": [row['category'] for row in results],
        "data": [row['total_sales'] if timeframe == 'all' else row['weekly_sales'] if timeframe == 'weekly' else row['monthly_sales'] if timeframe == 'monthly' else row['yearly_sales'] for row in results]
    }
    return jsonify(categories_data)

# Add new route to handle seller approval/rejection
@admin.route('/admin/seller/<int:seller_id>/<action>', methods=['POST'])
def manage_seller(seller_id, action):
    print(f"Received request to {action} seller {seller_id}")  # Debug log
    
    if action not in ['approve', 'reject']:
        return jsonify({'success': False, 'message': 'Invalid action'})
        
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # First get seller information
        cursor.execute("""
            SELECT s.*, c.id as customer_id, c.username 
            FROM seller s
            JOIN customer c ON s.customer_id = c.id
            WHERE s.id = %s
        """, (seller_id,))
        seller = cursor.fetchone()
        
        if not seller:
            return jsonify({'success': False, 'message': 'Seller not found'})
        
        # Update seller status
        cursor.execute("""
            UPDATE seller 
            SET approval_status = %s
            WHERE id = %s
        """, ('Approved' if action == 'approve' else 'Rejected', seller_id))
        
        # Create notification
        notification_message = (
            f"Your seller registration for shop '{seller['shop_name']}' has been {'approved' if action == 'approve' else 'rejected'}."
        )
        
        cursor.execute("""
            INSERT INTO notifications 
            (recipient_id, recipient_type, message, notification_type, is_read, created_at)
            VALUES (%s, %s, %s, %s, 0, NOW())
        """, (
            seller['customer_id'],
            'customer',
            notification_message,
            'seller_registration_' + action
        ))
            
        connection.commit()
        cursor.close()
        connection.close()
        
        return jsonify({
            'success': True,
            'message': f'Seller successfully {action}d'
        })
        
    except Exception as e:
        print(f"Error managing seller: {str(e)}")  # More detailed error logging
        return jsonify({
            'success': False,
            'message': f'An error occurred: {str(e)}'
        })

@admin.route('/admin/unban_user/<int:user_id>', methods=['POST'])
def unban_user(user_id):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        cursor.execute("UPDATE customer SET banned = 0 WHERE id = %s", (user_id,))
        connection.commit()
        flash('User has been unbanned successfully.', 'success')
    except Error as e:
        flash('An error occurred while unbanning the user.', 'error')
        print(f"Database error: {e}")
    finally:
        cursor.close()
        connection.close()
    
    return redirect(url_for('admin.index'))

@admin.route('/admin/user/<int:user_id>')
def get_user_details(user_id):
    # Add logic to fetch user details
    user = Customer.get_by_id(user_id)
    if user:
        return jsonify({
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'date_joined': user.date_joined.strftime('%Y-%m-%d %H:%M:%S'),
            'banned': user.banned
        })
    return jsonify({'error': 'User not found'}), 404

@admin.route('/admin/seller/<int:seller_id>')
def get_seller_details(seller_id):
    # Add logic to fetch seller details
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT s.*, c.username, c.email
            FROM seller s
            JOIN customer c ON s.customer_id = c.id
            WHERE s.id = %s
        """, (seller_id,))
        seller = cursor.fetchone()
        if seller:
            return jsonify(seller)
        return jsonify({'error': 'Seller not found'}), 404
    finally:
        cursor.close()
        connection.close()








