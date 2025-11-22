import random
from datetime import datetime, timedelta
import mysql.connector
import json
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import base64
import logging

logger = logging.getLogger(__name__)


# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='leantech'
    )


class OTP:
    @staticmethod
    def generate_otp(length=6):
        """Generate an OTP of specified length"""
        return ''.join([str(random.randint(0, 9)) for _ in range(length)])
    
    @staticmethod
    def save_otp(email, otp, purpose='generic', expiry_minutes=10):
        """
        Save OTP to database with improved handling
        
        :param email: Email address
        :param otp: OTP code
        :param purpose: Purpose of OTP (e.g., 'password_reset', 'seller_registration')
        :param expiry_minutes: Expiry time in minutes
        """
        conn = get_db_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            # Delete existing unused OTPs for the same email and purpose
            cursor.execute("""
                DELETE FROM otp 
                WHERE email = %s AND purpose = %s AND used = FALSE
            """, (email, purpose))
            
            # Insert new OTP with explicit expiry calculation
            cursor.execute("""
                INSERT INTO otp (email, otp_code, purpose, expiry, used, attempts)
                VALUES (%s, %s, %s, DATE_ADD(NOW(), INTERVAL %s MINUTE), FALSE, 0)
            """, (email, otp, purpose, expiry_minutes))
            
            conn.commit()
            return True
        except mysql.connector.Error as e:
            print(f"Error saving OTP: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def verify_otp(email, otp, purpose='generic', max_attempts=3):
        """
        Verify OTP with improved validation
        
        :param email: Email address
        :param otp: OTP code to verify
        :param purpose: Purpose of OTP
        :param max_attempts: Maximum number of verification attempts
        """
        conn = get_db_connection()
        if not conn:
            return False
        
        cursor = conn.cursor(dictionary=True)
        try:
            # Check for valid, unused OTP using MySQL's NOW()
            cursor.execute("""
                SELECT * FROM otp 
                WHERE email = %s 
                AND otp_code = %s 
                AND purpose = %s
                AND expiry > NOW() 
                AND used = FALSE
            """, (email, otp, purpose))
            
            result = cursor.fetchone()
            
            if result:
                # Check if max attempts exceeded
                if result['attempts'] >= max_attempts:
                    return False
                
                # Increment attempts
                cursor.execute("""
                    UPDATE otp 
                    SET attempts = attempts + 1 
                    WHERE email = %s AND otp_code = %s AND purpose = %s
                """, (email, otp, purpose))
                
                # If this is the last attempt, mark as used
                if result['attempts'] + 1 >= max_attempts:
                    cursor.execute("""
                        UPDATE otp 
                        SET used = TRUE 
                        WHERE email = %s AND purpose = %s
                    """, (email, purpose))
                
                conn.commit()
                return True
            return False
        except mysql.connector.Error as e:
            print(f"Error verifying OTP: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def mark_otp_used(email, purpose='generic'):
        """Mark OTP as used"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE otp 
                SET used = TRUE 
                WHERE email = %s AND purpose = %s
            """, (email, purpose))
            conn.commit()
            return True
        except mysql.connector.Error as e:
            print(f"Error marking OTP as used: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    @staticmethod
    def check_otp_attempts(email, purpose='generic'):
        """Check number of OTP attempts for an email"""
        conn = get_db_connection()
        if not conn:
            return 0
        
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT COALESCE(attempts, 0) as attempts 
                FROM otp 
                WHERE email = %s 
                AND purpose = %s
                AND used = FALSE 
                AND expiry > NOW()
                LIMIT 1
            """, (email, purpose))
            
            result = cursor.fetchone()
            return result['attempts'] if result else 0
        except mysql.connector.Error as e:
            print(f"Error checking OTP attempts: {e}")
            return 0
        finally:
            cursor.close()
            conn.close()


class Customer(UserMixin):
    def __init__(self, id=None, email=None, username=None, password_hash=None, billing_address=None,date_joined=None, profile_image=None, banned=None):
        self.id = id
        self.email = email
        self.username = username
        self.password_hash = password_hash
        self.billing_address = billing_address if billing_address else None
        self.date_joined = date_joined or datetime.utcnow()
        self.profile_image = profile_image
        self.banned = banned

    def get_id(self):
        """Required by Flask-Login"""
        return str(self.id)


    @staticmethod
    def create_customer(email, username, password):
        conn = get_db_connection()
        cursor = conn.cursor()
        password_hash = generate_password_hash(password, method='pbkdf2:sha256')
        
        cursor.execute("""
            INSERT INTO customer (email, username, password_hash, date_joined) 
            VALUES (%s, %s, %s, %s)""",
            (email, username, password_hash, datetime.utcnow()))
        
        # Get the ID of the newly created customer
        customer_id = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()

        # Return a new Customer instance
        return Customer(
            id=customer_id,
            email=email,
            username=username,
            password_hash=password_hash
        )
    
  
    @staticmethod
    def create_user(username, email, password=None, is_google_user=False):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Hash password if provided (not for Google users)
            hashed_password = generate_password_hash(password) if password else None
            
            cursor.execute("""
                INSERT INTO customer (username, email, password, is_google_user)
                VALUES (%s, %s, %s, %s)
            """, (username, email, hashed_password, is_google_user))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error creating user: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    
    
    @staticmethod
    def get_all_customers():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customer")
        users_data = cursor.fetchall()
        cursor.close()
        conn.close()

        return [
            Customer(
                id=user['id'],
                email=user['email'],
                username=user['username'],
                password_hash=user['password_hash'],
                date_joined=user['date_joined'],
                banned=user['banned']
            ) for user in users_data
        ]


    @staticmethod
    def get_by_id(user_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM customer WHERE id = %s", (user_id,))
            user_data = cursor.fetchone()
            if user_data:
                return Customer(
                    id=user_data['id'],
                    email=user_data['email'],
                    username=user_data['username'],
                    password_hash=user_data['password_hash'],
                    billing_address=user_data.get('billing_address'),
                    date_joined=user_data.get('date_joined'),
                    profile_image=user_data.get('profile_image')
                )
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_by_email(email):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customer WHERE email = %s", (email,))
        user_data = cursor.fetchone()
        cursor.close()
        conn.close()

        if user_data:
            return Customer(
                id=user_data['id'],
                email=user_data['email'],
                username=user_data['username'],
                password_hash=user_data['password_hash'],
                date_joined=user_data['date_joined']
            )
        return None

    @staticmethod
    def get_by_username(username):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customer WHERE username = %s", (username,))
        user_data = cursor.fetchone()
        cursor.close()
        conn.close()

        if user_data:
            return Customer(
                id=user_data['id'],
                email=user_data['email'],
                username=user_data['username'],
                password_hash=user_data['password_hash'],
                date_joined=user_data['date_joined']
            )
        return None
    
    def update_password(self, new_password):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        password_hash = generate_password_hash(new_password, method='pbkdf2:sha256')
        
        cursor.execute("""
            UPDATE customer 
            SET password_hash = %s 
            WHERE id = %s""",
            (password_hash, self.id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        self.password_hash = password_hash
        return True

    @staticmethod
    def verify_password(stored_password_hash, password):
        return check_password_hash(stored_password_hash, password)


    def save_billing_address(self, billing_address):
        """Save or update billing address for the customer"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Check if billing address exists
            cursor.execute("SELECT billing_address FROM customer WHERE id = %s", (self.id,))
            existing = cursor.fetchone()
            address_json = json.dumps(billing_address)
            
            cursor.execute("""
                UPDATE customer 
                SET billing_address = %s 
                WHERE id = %s""",
                (address_json, self.id))
            
            affected_rows = cursor.rowcount
            print(f"Affected rows: {affected_rows}")
            
            conn.commit()
            self.billing_address = billing_address  # Update the instance attribute
            return True
        except Exception as e:
            print(f"Error saving billing address: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def initiate_password_reset(email):
        """Initiate password reset process"""
        otp = OTP.generate_otp()
        if OTP.save_otp(email, otp, purpose='password_reset', expiry_minutes=15):
            return otp
        return None

    @staticmethod
    def reset_password(email, otp, new_password):
        """Reset user's password with OTP verification"""
        # Verify the OTP first
        if OTP.verify_otp(email, otp, purpose='password_reset'):
            conn = get_db_connection()
            cursor = conn.cursor()
            try:
                # Update password
                hashed_password = generate_password_hash(new_password, method='pbkdf2:sha256')
                cursor.execute("""
                    UPDATE customer 
                    SET password_hash = %s 
                    WHERE email = %s
                """, (hashed_password, email))
                
                conn.commit()
                
                # Mark OTP as used
                OTP.mark_otp_used(email, purpose='password_reset')
                return True
            except Exception as e:
                print(f"Error resetting password: {e}")
                return False
            finally:
                cursor.close()
                conn.close()
        return False

    def get_billing_address(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT billing_address FROM customer WHERE id = %s", (self.id,))
            result = cursor.fetchone()
            if result and result['billing_address']:
                return json.loads(result['billing_address'])
            return None
        except Exception as e:
            print(f"Error retrieving billing address: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @property
    def is_active(self):
        """Required by Flask-Login"""
        return True

    @property
    def is_authenticated(self):
        """Required by Flask-Login"""
        return True

    @property
    def is_anonymous(self):
        """Required by Flask-Login"""
        return False
    
    def register_as_seller(self, shop_name, first_name, last_name, email, phone, 
                    province, city, postcode, barangay, street, password, logo_path=None):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Use the same hashing method consistently
            password_hash = generate_password_hash(password, method='pbkdf2:sha256')
            
            shop_address = json.dumps({
                'first_name': first_name,
                'last_name': last_name,
                'email': email,
                'phone': phone,
                'province': province,
                'city': city,
                'postcode': postcode,
                'barangay': barangay,
                'street': street
            })
            
            # Debug print
            print(f"Storing password hash: {password_hash}")
            
            cursor.execute("""
                INSERT INTO seller (
                    customer_id, 
                    shop_name, 
                    shop_address,
                    password_hash, 
                    logo_path,
                    registration_date,
                    approval_status
                ) VALUES (%s, %s, %s, %s, %s, NOW(), 'Pending')
            """, (self.id, shop_name, shop_address, password_hash, logo_path))
            
            conn.commit()
            return True
            
        except Exception as e:
            print(f"Error registering seller: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    # Modify the is_seller method to check for approved status
    def is_seller(self):
        """Check if the customer is an approved seller"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT s.approval_status 
                FROM seller s
                WHERE s.customer_id = %s AND s.approval_status = 'Approved'
            """, (self.id,))
            result = cursor.fetchone()
            return result is not None
        except mysql.connector.Error as e:
            print(f"Error checking seller status: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    # New method to check seller request status
    def get_seller_request_status(self):
        """Get the current status of seller registration request"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT approval_status, shop_name, password_hash 
                FROM seller 
                WHERE customer_id = %s
                ORDER BY registration_date DESC
                LIMIT 1
            """, (self.id,))
            result = cursor.fetchone()
            return result
        except mysql.connector.Error as e:
            print(f"Error retrieving seller request status: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    def verify_seller_password(self, password):
        """Verify seller account password"""
        return self.verify_password(self.password_hash, password)

    @staticmethod
    def verify_password(stored_password_hash, password):
        return check_password_hash(stored_password_hash, password)
    
    def get_notifications(self, type='customer', limit=5):
        """Get notifications for the customer
        
        Args:
            type (str): Type of notifications to get ('customer' or 'seller')
            limit (int): Maximum number of notifications to return
            
        Returns:
            list: List of notification dictionaries
        """
        return Notification.get_notifications(self.id, type, limit)

    def update_profile_image(self, image_path):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE customer 
                SET profile_image = %s 
                WHERE id = %s""",
                (image_path, self.id))
            conn.commit()
            self.profile_image = image_path
            return True
        except Exception as e:
            print(f"Database error: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    def get_profile_image(self):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT profile_image 
                FROM customer 
                WHERE id = %s""", 
                (self.id,))
            result = cursor.fetchone()
            return result['profile_image'] if result else None
        except Exception as e:
            print(f"Error retrieving profile image: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

class Product:
    def __init__(self, id=None, product_name=None, shop_name=None, brandname=None, current_price=None, 
                 previous_price=None, in_stock=None, product_picture=None, description=None, 
                 full_specs=None, sold=None, category=None, flash_sale=None, date_added=None, 
                 archive=None, archive_date=None, avg_rating=0.0, review_count=0, comments=None):
        self.id = id
        self.product_name = product_name
        self.shop_name = shop_name
        self.brandname = brandname
        self.current_price = current_price
        self.previous_price = previous_price
        self.in_stock = in_stock
        # Split product_picture into list if it contains commas
        if product_picture and ',' in product_picture:
            self.product_picture = [img.strip() for img in product_picture.split(',')]
            self.primary_image = self.product_picture[0]  # Store first image as primary
        else:
            self.product_picture = product_picture
            self.primary_image = product_picture
        self.description = description
        self.full_specs = full_specs
        self.sold = sold
        self.category = category
        self.flash_sale = flash_sale
        self.date_added = date_added
        self.archive = archive
        self.archive_date = archive_date
        self.avg_rating = float(avg_rating) if avg_rating is not None else 0.0
        self.review_count = int(review_count) if review_count is not None else 0
        self.comments = comments or []


    @staticmethod
    def get_active_products():
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM product WHERE archive IS NULL"
        cursor.execute(query)
        products = cursor.fetchall()
        cursor.close()
        connection.close()
        return [Product(**product) for product in products]

    @staticmethod
    def get_all_products():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT p.*, s.shop_name
                FROM product p
                LEFT JOIN seller s ON p.shop_name = s.shop_name
                WHERE p.archive IS NULL
                ORDER BY p.id DESC
            """)
            products = cursor.fetchall()
            
            # Debug print
            print(f"Found {len(products)} products")
            for product in products:
                print(f"Product: {product}")
            
            # Process each product
            processed_products = []
            for product in products:
                if product:
                    # Handle product picture
                    if product.get('product_picture'):
                        if isinstance(product['product_picture'], str) and ',' in product['product_picture']:
                            pictures = [pic.strip() for pic in product['product_picture'].split(',')]
                            product['primary_image'] = pictures[0]
                        else:
                            product['primary_image'] = product['product_picture']
                    else:
                        product['primary_image'] = 'default.jpg'  # Default image if none exists
                        
                    processed_products.append(product)
                    
            return processed_products
        except Exception as e:
            print(f"Error getting products: {e}")
            return []
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def get_seller_products(seller_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT p.* 
                FROM product p
                JOIN seller s ON p.shop_name = s.shop_name
                WHERE s.customer_id = %s
            """, (seller_id,))
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_rating(product_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT AVG(rating) as avg_rating 
                FROM comments 
                WHERE product_id = %s
            """, (product_id,))
            result = cursor.fetchone()
            return round(result[0], 1) if result[0] else 0
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_rating_count(product_id):
        """Get the number of ratings for a product"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT COUNT(*) 
                FROM comments 
                WHERE product_id = %s AND rating IS NOT NULL
            """, (product_id,))
            result = cursor.fetchone()
            return result[0] if result else 0
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_top_selling_products():
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            id, 
            product_name, 
            shop_name, 
            brandname, 
            current_price, 
            previous_price, 
            in_stock, 
            product_picture, 
            description, 
            full_specs, 
            sold, 
            category,
            flash_sale,
            date_added,
            archive,
            archive_date
        FROM 
            product 
        WHERE 
            archive IS NULL  -- Optional: Exclude archive products if needed
        ORDER BY 
            sold DESC 
        LIMIT 10;
        """
    
        cursor.execute(query)
        top_products = cursor.fetchall()
        cursor.close()
        connection.close()
        
        return [Product(**product) for product in top_products]
    
 
    @staticmethod
    def get_product_by_name(product_name):
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            # First get the basic product info
            cursor.execute("""
                SELECT * FROM product 
                WHERE product_name = %s AND archive IS NULL
            """, (product_name,))
            
            product_data = cursor.fetchone()
            
            if not product_data:
                return None

            # Get ratings info
            cursor.execute("""
                SELECT 
                    COALESCE(AVG(rating), 0) as avg_rating,
                    COUNT(id) as review_count
                FROM comments 
                WHERE product_id = %s
            """, (product_data['id'],))
            
            rating_data = cursor.fetchone()
            product_data['avg_rating'] = float(rating_data['avg_rating']) if rating_data['avg_rating'] else 0.0
            product_data['review_count'] = rating_data['review_count'] if rating_data['review_count'] else 0

            # Get comments with customer information
            cursor.execute("""
                SELECT 
                    c.*,
                    cu.username as customer_name,
                    cu.profile_image,
                    cu.id as customer_id
                FROM comments c
                JOIN customer cu ON c.customer_id = cu.id
                WHERE c.product_id = %s
                ORDER BY c.created_at DESC
            """, (product_data['id'],))
            
            comments = cursor.fetchall()
            
            # Process comments
            processed_comments = []
            for comment in comments:
                # Ensure created_at is properly formatted
                if 'created_at' in comment and comment['created_at']:
                    comment['created_at'] = comment['created_at']
                processed_comments.append(comment)
                
            product_data['comments'] = processed_comments

            # Process full_specs
            if product_data.get('full_specs'):
                try:
                    if isinstance(product_data['full_specs'], str):
                        product_data['full_specs'] = json.loads(product_data['full_specs'])
                    elif isinstance(product_data['full_specs'], bytes):
                        product_data['full_specs'] = json.loads(product_data['full_specs'].decode('utf-8'))
                except:
                    product_data['full_specs'] = {}

            # Process product pictures
            if product_data.get('product_picture'):
                if isinstance(product_data['product_picture'], str) and ',' in product_data['product_picture']:
                    product_data['product_picture'] = [pic.strip() for pic in product_data['product_picture'].split(',')]

            return Product(**product_data)

        except Exception as e:
            print(f"Error in get_product_by_name: {e}")
            return None
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()


    @staticmethod
    def get_product_by_id(product_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Get product details with all fields
            cursor.execute("""
                SELECT 
                    p.*,
                    COALESCE(AVG(c.rating), 0) as avg_rating,
                    COUNT(DISTINCT c.id) as review_count
                FROM product p
                LEFT JOIN comments c ON p.id = c.product_id
                WHERE p.id = %s
                GROUP BY p.id
            """, (product_id,))
            product_data = cursor.fetchone()
            
            if not product_data:
                return None
                
            # Debug print
            print("Raw product data:", product_data)
            print("Raw full_specs:", product_data.get('full_specs'))
            
            # Handle full_specs
            if product_data.get('full_specs'):
                try:
                    if isinstance(product_data['full_specs'], str):
                        specs_dict = json.loads(product_data['full_specs'])
                    elif isinstance(product_data['full_specs'], bytes):
                        specs_dict = json.loads(product_data['full_specs'].decode('utf-8'))
                    else:
                        specs_dict = product_data['full_specs']
                    
                    print("Parsed specs_dict:", specs_dict)  # Debug print
                    product_data['full_specs'] = specs_dict
                    
                except json.JSONDecodeError as e:
                    print(f"Error decoding specs: {e}")
                    print("Problematic specs data:", product_data['full_specs'])
                    product_data['full_specs'] = {}
            
            # Create Product instance
            product = Product(**product_data)
            
            # Debug print
            print("Final product specs:", product.full_specs)
            
            return product
            
        except Exception as e:
            print(f"Error in get_product_by_id: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_products_by_category(category_name):
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM product WHERE category = %s"
        cursor.execute(query, (category_name,))
        products = cursor.fetchall()
        cursor.close()
        connection.close()
        return [Product(**product) for product in products]

    @staticmethod
    def get_dashboard_counts():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        counts = {}
        
        # Total products count
        cursor.execute("SELECT COUNT(*) as count FROM product where archive IS NULL")
        counts['total_products'] = cursor.fetchone()['count']
        
        # Pending payments count
        cursor.execute("SELECT COUNT(*) as count FROM `order` WHERE status = 'Pending'")
        counts['pending_payments'] = cursor.fetchone()['count']
        
        # To ship count
        cursor.execute("SELECT COUNT(*) as count FROM `order` WHERE status = 'To Ship'")
        counts['total_toship'] = cursor.fetchone()['count']
        
        # Shipped count
        cursor.execute("SELECT COUNT(*) as count FROM `order` WHERE status IN ('picked up by courier', 'arrived at logistics hub', 'for delivery')")
        counts['total_shipped'] = cursor.fetchone()['count']
        
        # Completed count
        cursor.execute("SELECT COUNT(*) as count FROM `order` WHERE status = 'Completed'")
        counts['total_completed'] = cursor.fetchone()['count']

        # Add pending cancellations count
        cursor.execute("SELECT COUNT(*) as count FROM cancellation WHERE cancellation_status = 'Pending'")
        counts['pending_cancellations'] = cursor.fetchone()['count']
        
        cursor.close()
        conn.close()
        return counts
    
    @staticmethod
    def get_dashboard_counts(seller_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Get seller's shop name
            cursor.execute("SELECT shop_name FROM seller WHERE customer_id = %s", (seller_id,))
            seller = cursor.fetchone()
            if not seller:
                return {
                    'total_products': 0,
                    'pending_payments': 0,
                    'total_toship': 0,
                    'total_shipped': 0,
                    'total_completed': 0
                }
            
            shop_name = seller['shop_name']
            
            # Get counts for this seller's shop
            cursor.execute("""
                SELECT 
                    COUNT(DISTINCT p.id) as total_products,
                    COUNT(DISTINCT CASE WHEN o.status = 'Pending' THEN o.order_id END) as pending_payments,
                    COUNT(DISTINCT CASE WHEN o.status = 'To Ship' THEN o.order_id END) as total_toship,
                    COUNT(DISTINCT CASE WHEN o.status IN ('Picked up by Courier', 'Arrived at Logistics Hub', 'For Delivery') THEN o.order_id END) as total_shipped,
                    COUNT(DISTINCT CASE WHEN o.status = 'Completed' THEN o.order_id END) as total_completed
                FROM seller s
                LEFT JOIN product p ON s.shop_name = p.shop_name
                LEFT JOIN `order` o ON p.id = o.product_link
                WHERE s.customer_id = %s
            """, (seller_id,))
            
            return cursor.fetchone()
        finally:
            cursor.close()
            conn.close()
    
     # Update add_product to use seller's shop name
    @staticmethod
    def add_product(shop_name, brandname, product_name, category, current_price, 
                previous_price, in_stock, product_picture, description, full_specs):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Convert full_specs to JSON string if it's not already
            if isinstance(full_specs, dict):
                full_specs_json = json.dumps(full_specs)
            else:
                full_specs_json = full_specs

            cursor.execute("""
                INSERT INTO product (
                    shop_name, brandname, product_name, category, 
                    current_price, previous_price, in_stock, 
                    product_picture, description, full_specs,
                    date_added
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
            """, (
                shop_name, brandname, product_name, category, 
                current_price, previous_price, in_stock, 
                product_picture, description, json.dumps(full_specs)
            ))
            
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error adding product: {e}")  # Add debug print
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def get_product_details(product_id, seller_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT 
                    p.id,
                    p.shop_name,
                    p.brandname,
                    p.product_name,
                    p.category,
                    p.current_price,
                    p.previous_price,
                    p.in_stock,
                    p.description,
                    p.full_specs,
                    COALESCE(p.product_picture, 'default.png') as product_picture,
                    p.flash_sale,
                    p.archive
                FROM product p
                JOIN seller s ON p.shop_name = s.shop_name
                WHERE p.id = %s AND s.customer_id = %s
            """, (product_id, seller_id))
            
            product = cursor.fetchone()
            
            if product:
                # Convert bytes to string for full_specs if needed
                if product['full_specs'] and isinstance(product['full_specs'], bytes):
                    product['full_specs'] = product['full_specs'].decode('utf-8')
                
                # Convert Decimal to float for prices if needed
                if product['current_price']:
                    product['current_price'] = float(product['current_price'])
                if product['previous_price']:
                    product['previous_price'] = float(product['previous_price'])
                    
                # Map the database column names to the expected frontend names
                return {
                    'id': product['id'],
                    'shop_name': product['shop_name'],
                    'brandname': product['brandname'],
                    'name': product['product_name'],
                    'category': product['category'],
                    'current_price': product['current_price'],
                    'previous_price': product['previous_price'],
                    'in_stock': product['in_stock'],
                    'description': product['description'],
                    'specifications': product['full_specs'],
                    'product_picture': product['product_picture'],
                    'flash_sale': bool(product['flash_sale']),
                    'archive': product['archive']
                }
                
            return None
            
        except Exception as e:
            print(f"Error getting product details: {e}")
            return None
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def update_product_details(id, data, seller_id):
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            # First verify the product belongs to this seller
            cursor.execute("""
                SELECT p.id FROM product p
                JOIN seller s ON p.shop_name = s.shop_name
                WHERE p.id = %s AND s.customer_id = %s
            """, (id, seller_id))
            
            if not cursor.fetchone():
                return False  # Product doesn't belong to this seller
            
            query = """
                UPDATE product 
                SET product_name = %s, current_price = %s, in_stock = %s, full_specs = %s
                WHERE id = %s
            """
            cursor.execute(query, (
                data.get('product_name'),
                float(data.get('current_price')),
                int(data.get('in_stock')),
                json.dumps(data.get('full_specs')),
                id
            ))
            connection.commit()
            return True
        except Exception as e:
            connection.rollback()
            print(f"Error updating product: {e}")
            return False
        finally:
            cursor.close()
            connection.close()

        
    @staticmethod
    def get_weekly_sales(seller_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT 
                    YEARWEEK(o.completed_at) AS week,
                    SUM(o.price * o.quantity) AS weekly_sales
                FROM `order` o
                JOIN product p ON o.product_link = p.id
                JOIN seller s ON p.shop_name = s.shop_name
                WHERE s.customer_id = %s
                AND o.status = 'Completed'
                GROUP BY week
                ORDER BY week DESC
                LIMIT 12
            """, (seller_id,))
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_stock(product_id, quantity_sold):
        """Decrease product stock after successful order"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # First check current stock
            cursor.execute("""
                SELECT in_stock, sold 
                FROM product 
                WHERE id = %s
                FOR UPDATE  # Lock the row for update
            """, (product_id,))
            result = cursor.fetchone()
            
            if not result:
                print("Product not found")
                return False
                
            current_stock, current_sold = result
            
            if current_stock < quantity_sold:
                print(f"Insufficient stock: current={current_stock}, requested={quantity_sold}")
                return False
                
            # Update both stock and sold quantities
            cursor.execute("""
                UPDATE product 
                SET in_stock = in_stock - %s, 
                    sold = sold + %s 
                WHERE id = %s 
                AND in_stock >= %s
            """, (quantity_sold, quantity_sold, product_id, quantity_sold))
            
            if cursor.rowcount == 0:
                print("No rows updated - stock might have changed")
                conn.rollback()
                return False
                
            conn.commit()
            return True
            
        except Exception as e:
            print(f"Error updating stock: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def search_products(query):
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Create search pattern with wildcards
        search_pattern = f"%{query}%"
        
        query = """
        SELECT * FROM product 
        WHERE archive IS NULL 
        AND (
            product_name LIKE %s 
            OR description LIKE %s 
            OR category LIKE %s 
            OR brandname LIKE %s
        )
        """
        
        cursor.execute(query, (search_pattern, search_pattern, search_pattern, search_pattern))
        products = cursor.fetchall()
        cursor.close()
        connection.close()
        
        return [Product(**product) for product in products]

    @staticmethod
    def check_low_stock(threshold=5):
        """Check for products with low stock and create notifications"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT p.*, s.customer_id as seller_id
                FROM product p
                JOIN seller s ON p.shop_name = s.shop_name
                WHERE p.in_stock <= %s AND p.archive = FALSE
            """, (threshold,))
            
            low_stock_products = cursor.fetchall()
            
            for product in low_stock_products:
                message = f"Only {product['in_stock']} units left of {product['product_name']}. Restock soon to avoid missed sales."
                Notification.create_notification(
                    recipient_id=product['seller_id'],
                    recipient_type='seller',
                    order_id=None,
                    message=message,
                    notification_type='low_stock'
                )
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def notify_product_sold(order_id):
        """Create notification when a product is sold"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT o.*, p.product_name, s.customer_id as seller_id,
                       c.username as customer_name
                FROM `order` o
                JOIN product p ON o.product_link = p.id
                JOIN seller s ON p.shop_name = s.shop_name
                JOIN customer c ON o.customer_link = c.id
                WHERE o.order_id = %s
            """, (order_id,))
            
            order = cursor.fetchone()
            if order:
                total_amount = float(order['price']) * int(order['quantity'])
                message = f"Your {order['product_name']} was purchased by {order['customer_name']}. Quantity: {order['quantity']}, Total: PHP {total_amount:,.2f}"
                
                Notification.create_notification(
                    recipient_id=order['seller_id'],
                    recipient_type='seller',
                    order_id=order_id,
                    message=message,
                    notification_type='product_sold'
                )
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def notify_income_update(seller_id):
        """Create notification for daily income updates"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Get today's total sales for the seller
            cursor.execute("""
                SELECT 
                    s.shop_name,
                    COALESCE(SUM(o.price * o.quantity), 0) as daily_total
                FROM seller s
                LEFT JOIN product p ON s.shop_name = p.shop_name
                LEFT JOIN `order` o ON p.id = o.product_link
                WHERE s.customer_id = %s
                AND DATE(o.placed_order_date) = CURDATE()
                AND o.status != 'Order Canceled'
                GROUP BY s.shop_name
            """, (seller_id,))
            
            result = cursor.fetchone()
            if result and result['daily_total'] > 0:
                message = f"Your sales for today have reached PHP {float(result['daily_total']):,.2f}. Keep up the great work!"
                
                Notification.create_notification(
                    recipient_id=seller_id,
                    recipient_type='seller',
                    order_id=None,
                    message=message,
                    notification_type='income_update'
                )
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_products_by_type(product_type, limit=10):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        try:
            if product_type == 'sale':
                query = """
                    SELECT p.*, GROUP_CONCAT(p.product_picture) as product_pictures 
                    FROM product p
                    WHERE p.flash_sale = 1 
                    AND p.archive IS NULL 
                    GROUP BY p.id
                    ORDER BY p.date_added DESC 
                    LIMIT %s
                """
            elif product_type == 'bestsellers':
                query = """
                    SELECT p.*, GROUP_CONCAT(p.product_picture) as product_pictures 
                    FROM product p
                    WHERE p.archive IS NULL 
                    GROUP BY p.id
                    ORDER BY p.sold DESC 
                    LIMIT %s
                """
            elif product_type == 'new':
                query = """
                    SELECT p.*, GROUP_CONCAT(p.product_picture) as product_pictures 
                    FROM product p
                    WHERE p.archive IS NULL 
                    GROUP BY p.id
                    ORDER BY p.date_added DESC 
                    LIMIT %s
                """
            elif product_type == 'popular':
                query = """
                    SELECT p.*, GROUP_CONCAT(p.product_picture) as product_pictures 
                    FROM product p
                    WHERE p.archive IS NULL 
                    GROUP BY p.id
                    ORDER BY p.sold DESC, p.date_added DESC 
                    LIMIT %s
                """
            else:
                return []

            cursor.execute(query, (limit,))
            products = cursor.fetchall()
            
            # Process the product pictures
            for product in products:
                if product['product_picture']:
                    # Split the pictures and take the first one as primary
                    pictures = product['product_picture'].split(',')
                    product['product_picture'] = pictures[0].strip()
                    
            return products

        except Exception as e:
            print(f"Error fetching {product_type} products: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_random_products(limit=3):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT *
                FROM product
                WHERE archive IS NULL
                ORDER BY RAND()
                LIMIT %s
            """, (limit,))
            products = cursor.fetchall()
            
            # Process each product to handle product pictures
            for product in products:
                if product.get('product_picture'):
                    if isinstance(product['product_picture'], str) and ',' in product['product_picture']:
                        pictures = [pic.strip() for pic in product['product_picture'].split(',')]
                        product['primary_image'] = pictures[0]  # First image as primary
                    else:
                        product['primary_image'] = product['product_picture']
                        
            return products
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_latest_comments(limit=2):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT 
                    c.*,
                    cu.username as customer_name,
                    cu.profile_image,  # Changed from profile_pic to profile_image
                    p.product_name
                FROM comments c
                JOIN customer cu ON c.customer_id = cu.id
                JOIN product p ON c.product_id = p.id
                ORDER BY c.created_at DESC
                LIMIT %s
            """, (limit,))
            
            comments = cursor.fetchall()
            
            for comment in comments:
                # Convert timestamp to "X days ago" format
                created_at = comment['created_at']
                now = datetime.now()
                delta = now - created_at
                
                if delta.days == 0:
                    if delta.seconds < 3600:
                        time_ago = f"{delta.seconds // 60} minutes ago"
                    else:
                        time_ago = f"{delta.seconds // 3600} hours ago"
                else:
                    time_ago = f"{delta.days} days ago"
                    
                comment['time_ago'] = time_ago
                
            return comments
        finally:
            cursor.close()
            conn.close()

class Cart:
    @staticmethod
    def get_item_quantity(user_id, product_id):
        """Get the current quantity of a specific item in the user's cart"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT quantity 
                FROM cart 
                WHERE customer_link = %s AND product_link = %s
            """, (user_id, product_id))
            result = cursor.fetchone()
            return result['quantity'] if result else 0
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def add_to_cart(user_id, product_id, quantity):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Check if item already exists in cart
            cursor.execute("""
                SELECT quantity 
                FROM cart 
                WHERE customer_link = %s AND product_link = %s
            """, (user_id, product_id))
            existing = cursor.fetchone()
            
            if existing:
                # Update existing cart item
                new_quantity = existing[0] + quantity
                cursor.execute("""
                    UPDATE cart 
                    SET quantity = %s 
                    WHERE customer_link = %s AND product_link = %s
                """, (new_quantity, user_id, product_id))
            else:
                # Insert new cart item
                cursor.execute("""
                    INSERT INTO cart (customer_link, product_link, quantity) 
                    VALUES (%s, %s, %s)
                """, (user_id, product_id, quantity))
            
            conn.commit()
            return True
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_quantity(user_id, product_id, increase=True):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Get current quantity
            cursor.execute("""
                SELECT quantity 
                FROM cart 
                WHERE customer_link = %s AND product_link = %s
            """, (user_id, product_id))
            result = cursor.fetchone()
            
            if result:
                current_quantity = result[0]
                new_quantity = current_quantity + (1 if increase else -1)
                
                if new_quantity > 0:
                    cursor.execute("""
                        UPDATE cart 
                        SET quantity = %s 
                        WHERE customer_link = %s AND product_link = %s
                    """, (new_quantity, user_id, product_id))
                    conn.commit()
                    return True
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_cart_items(user_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT c.*, p.product_name, p.current_price, p.product_picture, p.in_stock 
                FROM cart c 
                JOIN product p ON c.product_link = p.id 
                WHERE c.customer_link = %s
            """, (user_id,))
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def remove_from_cart(user_id, product_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                DELETE FROM cart 
                WHERE customer_link = %s AND product_link = %s
            """, (user_id, product_id))
            conn.commit()
            return True
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_cart_item_count(user_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT SUM(quantity) 
                FROM cart 
                WHERE customer_link = %s
            """, (user_id,))
            result = cursor.fetchone()
            return result[0] or 0
        finally:
            cursor.close()
            conn.close()

class Order:
    def __init__(self, id, quantity, price, status, payment_method, customer_link, product_link, shipping_details):
        self.id = id
        self.quantity = quantity
        self.price = price
        self.status = status
        self.payment_method = payment_method
        self.customer_link = customer_link
        self.product_link = product_link
        self.shipping_details = shipping_details  # Store shipping details as a JSON or a dict

    @staticmethod
    def create_order(customer_id, product_id, quantity, price, payment_method, shipping_details):
        """Create a new order"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Convert shipping details to JSON string
            shipping_details_json = json.dumps(shipping_details)
            
            # Insert the order
            cursor.execute("""
                INSERT INTO `order` (
                    customer_link,
                    product_link,
                    quantity,
                    price,
                    payment_method,
                    shipping_details,
                    status,
                    placed_order_date
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, NOW())
            """, (
                customer_id,
                product_id,
                quantity,
                price,
                payment_method,
                shipping_details_json,
                'Pending'  # Initial status
            ))
            
            order_id = cursor.lastrowid  # Get the ID of the newly created order
            conn.commit()
            
            # Create notification after successful order creation
            Order.create_order_notifications(order_id)
            return True
            
        except Exception as e:
            print(f"Error creating order: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()
            
    @staticmethod
    def create_order_notifications(order_id, status_change=False):
        """Create notifications for new orders and status changes"""
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            # Get complete order details
            cursor.execute("""
                SELECT o.*, p.product_name, p.in_stock, p.current_price,
                       s.customer_id as seller_id, s.shop_name,
                       c.username as customer_name
                FROM `order` o
                JOIN product p ON o.product_link = p.id
                JOIN seller s ON p.shop_name = s.shop_name
                JOIN customer c ON o.customer_link = c.id
                WHERE o.order_id = %s
            """, (order_id,))
            
            order = cursor.fetchone()
            if not order:
                print(f"Order {order_id} not found")
                return False

            total_amount = float(order['price']) * int(order['quantity'])

            if not status_change:

                customer_message = f"Your order has been placed and is being processed"
                Notification.create_notification(
                    recipient_id=order['customer_link'],
                    recipient_type='customer',
                    order_id=order_id,
                    message=customer_message,
                    notification_type='status_update'
                )

                # 1. New order notification
                new_order_message = (
                    f"New order received for {order['product_name']} "
                    f"({order['quantity']} units) from {order['customer_name']}. "
                    f"Total: PHP {total_amount:,.2f}"
                )
                Notification.create_notification(
                    recipient_id=order['seller_id'],
                    recipient_type='seller',
                    order_id=order_id,
                    message=new_order_message,
                    notification_type='new_order'
                )

                # 2. Product sold notification
                sold_message = (
                    f"Successfully sold {order['quantity']} unit(s) of {order['product_name']} "
                    f"for PHP {total_amount:,.2f}"
                )
                Notification.create_notification(
                    recipient_id=order['seller_id'],
                    recipient_type='seller',
                    order_id=order_id,
                    message=sold_message,
                    notification_type='product_sold'
                )

                # 3. Income update notification
                cursor.execute("""
                    SELECT SUM(o.price * o.quantity) as total_income
                    FROM `order` o
                    JOIN product p ON o.product_link = p.id
                    JOIN seller s ON p.shop_name = s.shop_name
                    WHERE s.customer_id = %s
                    AND o.status != 'Order Canceled'
                """, (order['seller_id'],))
                
                income_data = cursor.fetchone()
                total_income = income_data['total_income'] if income_data['total_income'] else 0
                
                income_message = f"Your total earnings have been updated to PHP {total_income:,.2f}"
                Notification.create_notification(
                    recipient_id=order['seller_id'],
                    recipient_type='seller',
                    order_id=order_id,
                    message=income_message,
                    notification_type='income_update'
                )

            # Check stock levels
            if order['in_stock'] <= 5:
                stock_message = (
                    f"{order['product_name']} is running low on stock! "
                    f"Only {order['in_stock']} units remaining."
                )
                Notification.create_notification(
                    recipient_id=order['seller_id'],
                    recipient_type='seller',
                    order_id=None,
                    message=stock_message,
                    notification_type='low_stock'
                )

            return True

        except Exception as e:
            print(f"Error creating order notifications: {str(e)}")
            return False
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    # Get all orders for a customer
    @staticmethod
    def get_orders(customer_id, status=None):
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Base query to get orders
        query = "SELECT * FROM `order` WHERE customer_link = %s"
        params = [customer_id]  # Start with the customer ID

        if status:
            query += " AND status = %s"  # Append status filter
            params.append(status)  # Add status to the parameters

        cursor.execute(query, params)
        orders = cursor.fetchall()
        cursor.close()
        connection.close()
        return orders

    @staticmethod
    def get_orders_by_status(status):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Join the `order` table with the `product` table and calculate the total as current_price * quantity
        if isinstance(status, (list, tuple)):
            placeholders = ', '.join(['%s'] * len(status))
            query = f"""
                SELECT o.*, p.product_name, p.current_price, (p.current_price * o.quantity) AS total
                FROM `order` AS o
                JOIN `product` AS p ON o.product_link = p.id
                WHERE o.status IN ({placeholders})
            """
            cursor.execute(query, status)
        else:
            query = """
                SELECT o.*, p.product_name, p.current_price, (p.current_price * o.quantity) AS total
                FROM `order` AS o
                JOIN `product` AS p ON o.product_link = p.id
                WHERE o.status = %s
            """
            cursor.execute(query, (status,))
            
        orders = cursor.fetchall()
        cursor.close()
        conn.close()
        return orders
    
    @staticmethod
    def get_seller_orders_by_status(seller_id, status):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Get seller's shop name
            cursor.execute("SELECT shop_name FROM seller WHERE customer_id = %s", (seller_id,))
            seller = cursor.fetchone()
            if not seller:
                return []
            
            shop_name = seller['shop_name']
            
            # Get orders for this seller's products
            if isinstance(status, (list, tuple)):
                placeholders = ', '.join(['%s'] * len(status))
                query = f"""
                    SELECT o.*, p.product_name, p.current_price, (p.current_price * o.quantity) AS total
                    FROM `order` o
                    JOIN product p ON o.product_link = p.id
                    WHERE p.shop_name = %s AND o.status IN ({placeholders})
                """
                cursor.execute(query, (shop_name, *status))
            else:
                query = """
                    SELECT o.*, p.product_name, p.current_price, (p.current_price * o.quantity) AS total
                    FROM `order` o
                    JOIN product p ON o.product_link = p.id
                    WHERE p.shop_name = %s AND o.status = %s
                """
                cursor.execute(query, (shop_name, status))
            
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()
    

    @staticmethod
    def update_status(order_id, new_status, seller_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        valid_statuses = ['To Ship', 'Picked up by Courier', 'Arrived at Logistics Hub', 'For Delivery', 'Completed']
        
        try:
            # First verify order belongs to seller
            cursor.execute("""
                SELECT o.order_id FROM `order` o
                JOIN product p ON o.product_link = p.id
                JOIN seller s ON p.shop_name = s.shop_name
                WHERE o.order_id = %s AND s.customer_id = %s
            """, (order_id, seller_id))
            
            if not cursor.fetchone():
                return False
                
            if new_status in valid_statuses:
                if new_status == 'To Ship':
                    cursor.execute("""
                        UPDATE `order`  
                        SET status = %s, 
                            order_accepted_date = NOW()
                        WHERE order_id = %s
                    """, (new_status, order_id))
                
                elif new_status == 'Picked up by Courier':
                    cursor.execute("""
                        UPDATE `order`  
                        SET status = %s, 
                            order_picked_up_by_courier_date = NOW()
                        WHERE order_id = %s
                    """, (new_status, order_id))
                
                elif new_status == 'Arrived at Logistics Hub':
                    cursor.execute("""
                        UPDATE `order`  
                        SET status = %s, 
                            order_arrived_at_logistics_date = NOW()
                        WHERE order_id = %s
                    """, (new_status, order_id))
                    
                elif new_status == 'For Delivery':
                    cursor.execute("""
                        UPDATE `order`  
                        SET status = %s, 
                            order_fordelivery_date = NOW()
                        WHERE order_id = %s
                    """, (new_status, order_id))
                
                elif new_status == 'Completed':
                    cursor.execute("""
                        UPDATE `order`  
                        SET status = %s, 
                            completed_at = NOW()
                        WHERE order_id = %s 
                        AND status = 'For Delivery'
                    """, (new_status, order_id))
                    
                    # Check if the update was successful
                    if cursor.rowcount == 0:
                        raise ValueError("Order cannot be marked as completed. It must be in 'For Delivery' status.")
                        
                conn.commit()
                return True
            else:
                raise ValueError(f"Invalid status: {new_status}")
                
        except mysql.connector.Error as err:
            conn.rollback()
            print(f"Database error: {err}")
            return False
        except ValueError as ve:
            conn.rollback()
            print(f"Validation error: {ve}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def create_status_notification(order_id, status):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # First, check if a notification for this order and status already exists
            cursor.execute("""
                SELECT id FROM notifications 
                WHERE order_id = %s 
                AND message LIKE %s 
                AND created_at >= DATE_SUB(NOW(), INTERVAL 1 MINUTE)
            """, (order_id, f"%{status}%"))
            
            existing_notification = cursor.fetchone()
            if existing_notification:
                # If a recent notification exists for this status, don't create a new one
                return False

            # Get order details
            cursor.execute("""
                SELECT o.*, c.id as customer_id, c.username as customer_name,
                       p.product_name, s.shop_name
                FROM `order` o
                JOIN customer c ON o.customer_link = c.id
                JOIN product p ON o.product_link = p.id
                JOIN seller s ON p.shop_name = s.shop_name
                WHERE o.order_id = %s
            """, (order_id,))
            
            order = cursor.fetchone()
            
            if order:
                # Create customer notification with appropriate message
                customer_message = ""
                if status == 'Pending':
                    customer_message = f"Your order has been placed and is being processed"
                elif status == 'Completed':
                    customer_message = f"Your order has been delivered"
                elif status == 'To Ship':
                    customer_message = f"Your order is confirmed"
                elif status == 'Picked up by Courier':
                    customer_message = f"Your order has been picked up by our courier"
                elif status == 'Arrived at Logistics Hub':
                    customer_message = f"Your order has arrived at our logistics hub"
                elif status == 'For Delivery':
                    customer_message = f"Your order is out for delivery"
                elif status == 'Order Canceled':
                    customer_message = f"Your order has been canceled"

                # Create the notification
                Notification.create_notification(
                    recipient_id=order['customer_id'],
                    recipient_type='customer',
                    order_id=order_id,
                    message=customer_message,
                    notification_type='status_update'
                )
                
                return True
            return False
            
        except Exception as e:
            print(f"Error creating status notification: {e}")
            return False
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def get_weekly_sales(seller_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Get the seller's shop name
            cursor.execute("""
                SELECT shop_name 
                FROM seller 
                WHERE customer_id = %s
            """, (seller_id,))
            seller = cursor.fetchone()
            
            if not seller:
                return []
            
            # Get current and previous week sales
            cursor.execute("""
                SELECT 
                    YEARWEEK(o.completed_at) AS week,
                    COALESCE(SUM(o.price * o.quantity), 0) AS weekly_sales
                FROM `order` o
                JOIN product p ON o.product_link = p.id
                WHERE p.shop_name = %s
                    AND o.status = 'Completed'
                    AND o.completed_at IS NOT NULL
                    AND YEARWEEK(o.completed_at) >= YEARWEEK(DATE_SUB(NOW(), INTERVAL 1 WEEK))
                GROUP BY YEARWEEK(o.completed_at)
                ORDER BY week DESC
            """, (seller['shop_name'],))
            
            recent_results = cursor.fetchall()
            
            # Get historical weekly sales for the chart
            cursor.execute("""
                SELECT 
                    YEARWEEK(o.completed_at) AS week,
                    COALESCE(SUM(o.price * o.quantity), 0) AS weekly_sales
                FROM `order` o
                JOIN product p ON o.product_link = p.id
                WHERE p.shop_name = %s
                    AND o.status = 'Completed'
                    AND o.completed_at IS NOT NULL
                GROUP BY week
                ORDER BY week DESC
                LIMIT 12
            """, (seller['shop_name'],))
            
            all_results = cursor.fetchall()
            
            # Debug prints
            print(f"Recent results: {recent_results}")
            print(f"All results: {all_results}")
            
            # Get current and previous week numbers
            cursor.execute("SELECT YEARWEEK(NOW())")
            current_week_num = cursor.fetchone()['YEARWEEK(NOW())']
            
            cursor.execute("SELECT YEARWEEK(DATE_SUB(NOW(), INTERVAL 1 WEEK))")
            prev_week_num = cursor.fetchone()['YEARWEEK(DATE_SUB(NOW(), INTERVAL 1 WEEK))']
            
            # Format the results
            current_week_sales = 0
            previous_week_sales = 0
            
            for row in recent_results:
                if row['week'] == current_week_num:
                    current_week_sales = float(row['weekly_sales'])
                elif row['week'] == prev_week_num:
                    previous_week_sales = float(row['weekly_sales'])
            
            formatted_results = []
            for row in all_results:
                formatted_results.append({
                    'week': int(row['week']),
                    'weekly_sales': float(row['weekly_sales'])
                })
            
            # If no results, create default entry
            if not formatted_results:
                formatted_results.append({
                    'week': current_week_num,
                    'weekly_sales': 0
                })
            
            # Add current and previous week sales
            formatted_results[0]['current_week'] = current_week_sales
            formatted_results[0]['previous_week'] = previous_week_sales
                
            return formatted_results
            
        except Exception as e:
            print(f"Error getting weekly sales: {e}")
            return [{'week': 0, 'weekly_sales': 0, 'current_week': 0, 'previous_week': 0}]
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def get_order_by_id(order_id):
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        try:
            query = """
                SELECT o.*, p.product_name, p.brandname, p.product_picture,
                       c.created_at as cancellation_requested_date,
                       c.updated_at as cancellation_updated_date,
                       c.reason as cancellation_reason,
                       c.cancellation_status
                FROM `order` o
                LEFT JOIN product p ON o.product_link = p.id
                LEFT JOIN cancellation c ON o.order_id = c.order_id
                WHERE o.order_id = %s
                ORDER BY c.created_at DESC
                LIMIT 1
            """
            
            cursor.execute(query, (order_id,))
            order = cursor.fetchone()
            
            if order:
                # Parse shipping_details if present
                if order.get('shipping_details'):
                    try:
                        order['shipping_details'] = json.loads(order['shipping_details'])
                    except json.JSONDecodeError:
                        order['shipping_details'] = {}
                return order

            return None

        except mysql.connector.Error as err:
            print(f"Database error: {err}")
            return None
        finally:
            cursor.close()
            connection.close()

    @staticmethod
    def get_total_sales():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT 
                DATE_FORMAT(completed_at, '%Y-%m-%d') AS date,  -- Format the date
                SUM(price * quantity) AS overall_sales
            FROM `order` 
            WHERE status = 'Completed'
            GROUP BY date
            ORDER BY date DESC
            LIMIT 12
        """)
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return results

    @staticmethod
    def get_monthly_sales():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT 
                DATE_FORMAT(completed_at, '%Y-%m') AS month,  -- Format the date
                SUM(price * quantity) AS monthly_sales
            FROM `order` 
            WHERE status = 'Completed'
            GROUP BY month
            ORDER BY month DESC
            LIMIT 12
        """)
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return results

    @staticmethod
    def get_annual_sales():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT 
                YEAR(completed_at) AS year,  -- Format the date
                SUM(price * quantity) AS yearly_sales
            FROM `order` 
            WHERE status = 'Completed'
            GROUP BY year
            ORDER BY year DESC
            LIMIT 5
        """)
        
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return results

    @staticmethod
    def get_all_sales_by_category():
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            p.category, 
            SUM(o.quantity) AS total_sold,
            SUM(o.price * o.quantity) AS total_sales
        FROM 
            `order` o
        JOIN 
            product p ON o.product_link = p.id
        WHERE 
            o.status = 'Completed'
        GROUP BY 
            p.category
        """
        
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        connection.close()
        return results

    @staticmethod
    def get_weekly_sales_by_category():
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            p.category, 
            SUM(o.quantity) AS weekly_sold,
            SUM(o.price * o.quantity) AS weekly_sales
        FROM 
            `order` o
        JOIN 
            product p ON o.product_link = p.id
        WHERE 
            o.status = 'Completed' AND 
            YEARWEEK(o.completed_at, 1) = YEARWEEK(CURDATE(), 1)  -- Current week
        GROUP BY 
            p.category;
        """
        
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        connection.close()
        
        print("Weekly Sales Results:", results)  # Debugging line
        return results

    @staticmethod
    def get_monthly_sales_by_category():
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            p.category, 
            SUM(o.quantity) AS monthly_sold,
            SUM(o.price * o.quantity) AS monthly_sales
        FROM 
            `order` o
        JOIN 
            product p ON o.product_link = p.id
        WHERE 
            o.status = 'Completed' AND 
            MONTH(o.completed_at) = MONTH(CURDATE()) AND 
            YEAR(o.completed_at) = YEAR(CURDATE())  -- Current month
        GROUP BY 
            p.category
        """
        
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        connection.close()
        return results
    
    @staticmethod
    def get_yearly_sales_by_category():
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            p.category, 
            SUM(o.quantity) AS yearly_sold,
            SUM(o.price * o.quantity) AS yearly_sales
        FROM 
            `order` o
        JOIN 
            product p ON o.product_link = p.id
        WHERE 
            o.status = 'Completed' AND 
            YEAR(o.completed_at) = YEAR(CURDATE())  -- Current year
        GROUP BY 
            p.category
        """
        
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        connection.close()
        return results
    
    @staticmethod
    def get_total_revenue():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = """
            SELECT COALESCE(SUM(price * quantity), 0) as total_revenue
            FROM `order`
            WHERE status = 'Completed'
        """
        
        cursor.execute(query)
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        
        return float(result['total_revenue']) if result['total_revenue'] else 0.0
    
    @staticmethod
    def get_revenue_change():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get today's revenue
        query_today = """
            SELECT COALESCE(SUM(price * quantity), 0) as revenue
            FROM `order`
            WHERE status = 'Completed'
            AND DATE(completed_at) = CURDATE()
        """
        
        # Get yesterday's revenue
        query_yesterday = """
            SELECT COALESCE(SUM(price * quantity), 0) as revenue
            FROM `order`
            WHERE status = 'Completed'
            AND DATE(completed_at) = DATE_SUB(CURDATE(), INTERVAL 1 DAY)
        """
        
        cursor.execute(query_today)
        today_revenue = cursor.fetchone()['revenue']
        
        cursor.execute(query_yesterday)
        yesterday_revenue = cursor.fetchone()['revenue']
        
        cursor.close()
        conn.close()
        
        if yesterday_revenue == 0:
            percent_change = 100 if today_revenue > 0 else 0
        else:
            percent_change = ((today_revenue - yesterday_revenue) / yesterday_revenue) * 100
            
        return round(percent_change, 2)

    @staticmethod
    def get_commission_stats():
        commission_rate = 0.05  # 5% commission
        total_revenue = Order.get_total_revenue()
        total_commission = total_revenue * commission_rate
        
        # Calculate commission change percentage (similar to revenue change)
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        query_today = """
            SELECT COALESCE(SUM(price * quantity), 0) as revenue
            FROM `order`
            WHERE status = 'Completed'
            AND DATE(completed_at) = CURDATE()
        """
        
        query_yesterday = """
            SELECT COALESCE(SUM(price * quantity), 0) as revenue
            FROM `order`
            WHERE status = 'Completed'
            AND DATE(completed_at) = DATE_SUB(CURDATE(), INTERVAL 1 DAY)
        """
        
        cursor.execute(query_today)
        today_commission = cursor.fetchone()['revenue'] * commission_rate
        
        cursor.execute(query_yesterday)
        yesterday_commission = cursor.fetchone()['revenue'] * commission_rate
        
        if yesterday_commission == 0:
            percent_change = 100 if today_commission > 0 else 0
        else:
            percent_change = ((today_commission - yesterday_commission) / yesterday_commission) * 100
            
        return {
            'total': round(total_commission, 2),
            'percent_change': round(percent_change, 2)
        }
    
    @staticmethod
    def create_cancellation_request(order_id, user_id, reason):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # First, get the order details with all necessary information
            cursor.execute("""
                SELECT 
                    o.order_id,
                    o.customer_link,
                    o.product_link,
                    o.quantity,
                    o.price,
                    o.status,
                    o.payment_method,
                    p.shop_name,
                    p.product_name,
                    p.category,
                    p.product_picture,
                    s.id as seller_id
                FROM `order` o
                JOIN product p ON o.product_link = p.id
                JOIN seller s ON p.shop_name = s.shop_name
                WHERE o.order_id = %s AND o.customer_link = %s
            """, (order_id, user_id))
            
            order = cursor.fetchone()
            if not order:
                print(f"No order found for order_id={order_id} and customer_link={user_id}")
                return False

            # Calculate total
            total = float(order['price']) * int(order['quantity'])
                
            # Insert into cancellation table
            cursor.execute("""
                INSERT INTO cancellation (
                    order_id,
                    customer_id,
                    product_id,
                    shop,
                    name,
                    category,
                    quantity,
                    price,
                    total,
                    payment_id,
                    reason,
                    image,
                    cancellation_status,
                    created_at
                ) VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, NOW()
                )
            """, (
                order['order_id'],
                order['customer_link'],
                order['product_link'],
                order['shop_name'],
                order['product_name'],
                order['category'],
                order['quantity'],
                order['price'],
                total,
                order['payment_method'],
                reason,
                order['product_picture'],
                'Pending'
            ))
            
            # Update order status
            cursor.execute("""
                UPDATE `order` 
                SET status = 'Pending Cancellation'
                WHERE order_id = %s
            """, (order_id,))
            
            conn.commit()
            
            # Create notification for seller - updated to match notifications table schema
            Notification.create_notification(
                recipient_id=order['seller_id'],
                recipient_type='seller',
                notification_type='cancellation_request',
                message=f'Cancellation request received for Order #{order_id} - {order["product_name"]}. Reason: {reason}',
                order_id=order_id,  # Changed from reference_id to order_id
            )
            
            return True
            
        except Exception as e:
            print(f"Error creating cancellation request: {e}")
            conn.rollback()
            return False
            
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_order_info(order_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT o.order_id, o.customer_link as customer_id, 
                       p.product_name, o.status
                FROM `order` o
                JOIN product p ON o.product_link = p.id
                WHERE o.order_id = %s
            """, (order_id,))
            return cursor.fetchone()
        except Exception as e:
            print(f"Error fetching order info: {e}")
            return None
        finally:
            cursor.close()
            conn.close()
    
    @staticmethod
    def get_all_sales():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = """
            SELECT 
                DATE(completed_at) as date,
                SUM(price * quantity) as daily_sales
            FROM `order` 
            WHERE status = 'Completed'
                AND completed_at IS NOT NULL
            GROUP BY DATE(completed_at)
            ORDER BY date DESC
        """
        
        try:
            cursor.execute(query)
            results = cursor.fetchall()
            return results
        except Exception as e:
            print(f"Error getting all sales: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

class Cancellation:
    def __init__(self, id=None, order_id=None, reason=None, cancellation_status=None, 
                 created_at=None, updated_at=None):
        self.id = id
        self.order_id = order_id
        self.reason = reason
        self.cancellation_status = cancellation_status
        self.created_at = created_at
        self.updated_at = updated_at

    @staticmethod
    def get_cancellation_by_order_id(order_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Get cancellation details
            cursor.execute("""
                SELECT c.*, 
                       c.created_at as cancellation_requested_date,
                       c.updated_at as cancellation_updated_date,
                       c.cancellation_status,
                       c.reason as cancellation_reason
                FROM cancellation c
                WHERE c.order_id = %s
                ORDER BY c.created_at DESC
                LIMIT 1
            """, (order_id,))
            
            result = cursor.fetchone()
            
            if result:
                # Update the order table with cancellation dates
                cursor.execute("""
                    UPDATE `order`
                    SET cancellation_requested_date = %s,
                        cancellation_updated_date = %s,
                        cancellation_reason = %s
                    WHERE order_id = %s
                """, (
                    result['created_at'],
                    result['updated_at'],
                    result['reason'],
                    order_id
                ))
                conn.commit()
                
            return result
            
        except Exception as e:
            print(f"Error getting cancellation details: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def create_cancellation(order_id, reason):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO cancellations (order_id, reason, cancellation_status, created_at)
                VALUES (%s, %s, 'Pending', NOW())
            """, (order_id, reason))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error creating cancellation: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_cancellation_status(order_id, status):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE cancellations 
                SET cancellation_status = %s,
                    updated_at = NOW()
                WHERE order_id = %s
            """, (status, order_id))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating cancellation status: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_seller_pending_cancellations(seller_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # First get the seller's shop name
            cursor.execute("""
                SELECT shop_name 
                FROM seller 
                WHERE customer_id = %s
            """, (seller_id,))
            
            seller = cursor.fetchone()
            if not seller:
                print(f"No seller found for ID: {seller_id}")
                return []
            
            # Then get the cancellations for that shop
            cursor.execute("""
                SELECT 
                    c.*,
                    cu.username as customer_name
                FROM cancellation c
                JOIN customer cu ON c.customer_id = cu.id
                WHERE c.shop = %s
                AND c.cancellation_status = 'Pending'
                ORDER BY c.created_at DESC
            """, (seller['shop_name'],))
            
            results = cursor.fetchall()
            print(f"Found {len(results)} cancellations for shop: {seller['shop_name']}")  # Debug print
            return results
            
        except Exception as e:
            print(f"Error getting pending cancellations: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_status(cancel_id, new_status, user_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Start transaction
            conn.start_transaction()
            
            # First get the order details from cancellation
            cursor.execute("""
                SELECT order_id, customer_id
                FROM cancellation
                WHERE cancel_id = %s
            """, (cancel_id,))
            cancel_info = cursor.fetchone()
            
            if not cancel_info:
                raise Exception("Cancellation not found")

            # Update cancellation status
            cursor.execute("""
                UPDATE cancellation 
                SET cancellation_status = %s,
                    updated_at = NOW()
                WHERE cancel_id = %s
            """, (new_status, cancel_id))

            # Update order status
            cursor.execute("""
                UPDATE `order`
                SET status = %s
                WHERE order_id = %s
            """, (new_status, cancel_info['order_id']))

            conn.commit()
            return True

        except Exception as e:
            print(f"Error updating cancellation status: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def decline_cancellation(cancel_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE cancellation 
                SET cancellation_status = 'Declined',
                    updated_at = CURRENT_TIMESTAMP
                WHERE cancel_id = %s
            """, (cancel_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error declining cancellation: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_profile_image(user_id, image_path):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # First check if the profile_image column exists
            cursor.execute("""
                SELECT COUNT(*) 
                FROM information_schema.columns 
                WHERE table_name='customer' 
                AND column_name='profile_image'
            """)
            if cursor.fetchone()[0] == 0:
                # Create the column if it doesn't exist
                cursor.execute("""
                    ALTER TABLE customer 
                    ADD COLUMN profile_image VARCHAR(255)
                """)
                conn.commit()

            # Update the profile image
            cursor.execute("""
                UPDATE customer 
                SET profile_image = %s 
                WHERE id = %s""",
                (image_path, user_id))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Database error: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    def get_profile_image(self):
        """Get the user's profile image path"""
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT profile_image 
                FROM customer 
                WHERE id = %s""", 
                (self.id,))
            result = cursor.fetchone()
            return result['profile_image'] if result else None
        except Exception as e:
            print(f"Error retrieving profile image: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def create_from_order(order, status='Pending'):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO cancellation (
                    shop,
                    name,
                    category,
                    quantity,
                    price,
                    total,
                    payment_id,
                    cancellation_status,
                    image
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                order['shop'],
                order['name'],
                order['category'],
                order['quantity'],
                order['price'],
                order['total'],
                order['payment_id'],
                status,
                order.get('image', '')  # Use empty string if image is not provided
            ))
            
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creating cancellation: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_seller_completed_cancellations(seller_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # First get the seller's shop name
            cursor.execute("""
                SELECT shop_name 
                FROM seller 
                WHERE customer_id = %s
            """, (seller_id,))
            
            seller = cursor.fetchone()
            if not seller:
                return []
            
            # Get completed cancellations for that shop
            cursor.execute("""
                SELECT 
                    c.*,
                    cu.username as customer_name
                FROM cancellation c
                JOIN customer cu ON c.customer_id = cu.id
                WHERE c.shop = %s
                AND c.cancellation_status = 'Cancelled'
                ORDER BY c.updated_at DESC
            """, (seller['shop_name'],))
            
            return cursor.fetchall()
            
        except Exception as e:
            print(f"Error getting completed cancellations: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

class Admin:
    @staticmethod
    def get_by_user(user):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admin WHERE user = %s", (user,))
        admin_data = cursor.fetchone()
        cursor.close()
        conn.close()

        if admin_data:
            return Admin(
                id= admin_data['id'],
                username=admin_data['user'],
                password=admin_data['password']

            )
        return None

    @staticmethod
    def verify_password(stored_password, password):
        return check_password_hash(stored_password, password)

class VisitorLog:
    def __init__(self, id=None, visitor_ip=None, visit_datetime=None, page_visited=None, user_agent=None, session_id=None):
        self.id = id
        self.visitor_ip = visitor_ip
        self.visit_datetime = visit_datetime
        self.page_visited = page_visited
        self.user_agent = user_agent
        self.session_id = session_id

    @staticmethod
    def log_visit(visitor_ip, page_visited, user_agent, session_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO visitor_logs 
                (visitor_ip, page_visited, user_agent, session_id) 
                VALUES (%s, %s, %s, %s)
            """, (visitor_ip, page_visited, user_agent, session_id))
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_visitor_stats():
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get total unique visitors today
        query_today = """
            SELECT COUNT(DISTINCT visitor_ip) as count
            FROM visitor_logs
            WHERE DATE(visit_datetime) = CURDATE()
        """
        
        # Get total unique visitors yesterday
        query_yesterday = """
            SELECT COUNT(DISTINCT visitor_ip) as count
            FROM visitor_logs
            WHERE DATE(visit_datetime) = DATE_SUB(CURDATE(), INTERVAL 1 DAY)
        """
        
        # Get total unique visitors overall
        query_total = """
            SELECT COUNT(DISTINCT visitor_ip) as count
            FROM visitor_logs
        """
        
        cursor.execute(query_today)
        today_count = cursor.fetchone()['count']
        
        cursor.execute(query_yesterday)
        yesterday_count = cursor.fetchone()['count']
        
        cursor.execute(query_total)
        total_count = cursor.fetchone()['count']
        
        # Calculate percent change
        if yesterday_count == 0:
            percent_change = 100 if today_count > 0 else 0
        else:
            percent_change = ((today_count - yesterday_count) / yesterday_count) * 100
            
        cursor.close()
        conn.close()
        
        return {
            'total': total_count,
            'today': today_count,
            'percent_change': round(percent_change, 2)
        }

class Wishlist:
    @staticmethod
    def add_to_wishlist(user_id, product_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Check if item already exists in wishlist
            cursor.execute("""
                SELECT * FROM wishlist 
                WHERE customer_link = %s AND product_link = %s
            """, (user_id, product_id))
            
            if not cursor.fetchone():
                cursor.execute("""
                    INSERT INTO wishlist (customer_link, product_link) 
                    VALUES (%s, %s)
                """, (user_id, product_id))
                conn.commit()
                return True
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def remove_from_wishlist(user_id, product_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                DELETE FROM wishlist 
                WHERE customer_link = %s AND product_link = %s
            """, (user_id, product_id))
            conn.commit()
            return True
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_wishlist_items(user_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT w.*, p.* 
                FROM wishlist w 
                JOIN product p ON w.product_link = p.id 
                WHERE w.customer_link = %s
            """, (user_id,))
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_wishlist_count(user_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT COUNT(*) 
                FROM wishlist 
                WHERE customer_link = %s
            """, (user_id,))
            return cursor.fetchone()[0]
        finally:
            cursor.close()
            conn.close()

class Notification:
    @staticmethod
    def create_notification(recipient_id, recipient_type, order_id, message, notification_type):
        """Create a new notification"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO notifications 
                (recipient_id, recipient_type, order_id, message, notification_type, is_read)
                VALUES (%s, %s, %s, %s, %s, FALSE)
            """, (recipient_id, recipient_type, order_id, message, notification_type))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error creating notification: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_notifications(recipient_id, recipient_type, limit=10):
        """Get notifications with proper error handling and duplicate prevention"""
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            if recipient_type == 'seller':
                # Original query for seller notifications
                query = """
                    SELECT 
                        n.*,
                        o.status as status,
                        p.product_name,
                        c.username as customer_name,
                        s.shop_name,
                        (o.price * o.quantity) as total_amount
                    FROM notifications n
                    LEFT JOIN `order` o ON n.order_id = o.order_id
                    LEFT JOIN product p ON o.product_link = p.id
                    LEFT JOIN customer c ON o.customer_link = c.id
                    LEFT JOIN seller s ON p.shop_name = s.shop_name
                    WHERE n.recipient_id = %s 
                    AND n.recipient_type = 'seller'
                    ORDER BY n.created_at DESC
                    LIMIT %s
                """
                cursor.execute(query, (recipient_id, limit))
            else:
                # Modified query for customer notifications to prevent duplicates
                query = """
                    SELECT DISTINCT
                        n.*,
                        o.status as status,
                        p.product_name,
                        c.username as customer_name,
                        s.shop_name,
                        (o.price * o.quantity) as total_amount
                    FROM notifications n
                    LEFT JOIN `order` o ON n.order_id = o.order_id
                    LEFT JOIN product p ON o.product_link = p.id
                    LEFT JOIN customer c ON o.customer_link = c.id
                    LEFT JOIN seller s ON p.shop_name = s.shop_name
                    WHERE n.recipient_id = %s 
                    AND n.recipient_type = 'customer'
                    GROUP BY n.order_id, o.status
                    ORDER BY n.created_at DESC
                    LIMIT %s
                """
                cursor.execute(query, (recipient_id, limit))
            
            return cursor.fetchall()
            
        except Exception as e:
            logger.error(f"Error fetching notifications: {str(e)}")
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    @staticmethod
    def mark_as_read(notification_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE notifications 
                SET is_read = TRUE 
                WHERE id = %s
            """, (notification_id,))
            conn.commit()
            return True
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_unread_count(recipient_id, recipient_type):
        """Get count of unread notifications for a specific recipient type"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            if recipient_type == 'seller':
                # For sellers, only count if they're approved
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM notifications n
                    JOIN seller s ON n.recipient_id = s.customer_id
                    WHERE n.recipient_id = %s 
                    AND n.recipient_type = 'seller'
                    AND s.approval_status = 'Approved'
                    AND n.is_read = FALSE
                """, (recipient_id,))
            else:
                # For customers, count their unread notifications
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM notifications 
                    WHERE recipient_id = %s 
                    AND recipient_type = 'customer'
                    AND is_read = FALSE
                """, (recipient_id,))
            
            return cursor.fetchone()[0]
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_notification_count(recipient_id, recipient_type):
        """Get total count of notifications for a recipient"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT COUNT(*) 
                FROM notifications 
                WHERE recipient_id = %s 
                AND recipient_type = %s
            """, (recipient_id, recipient_type))
            return cursor.fetchone()[0]
        except Exception as e:
            print(f"Error getting notification count: {e}")
            return 0
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def cleanup_old_notifications(days_old=30):
        """Delete notifications older than specified days"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                DELETE FROM notifications 
                WHERE created_at < DATE_SUB(NOW(), INTERVAL %s DAY)
            """, (days_old,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error cleaning up notifications: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def mark_all_as_read(recipient_id, recipient_type):
        """Mark all notifications as read for a recipient"""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE notifications 
                SET is_read = TRUE 
                WHERE recipient_id = %s 
                AND recipient_type = %s
            """, (recipient_id, recipient_type))
            conn.commit()
            return True
        finally:
            cursor.close()
            conn.close()


class Comment:
    def __init__(self, id=None, text=None, rating=None, created_at=None, customer_id=None, product_id=None, customer_name=None):
        self.id = id
        self.text = text
        self.rating = rating
        self.created_at = created_at
        self.customer_id = customer_id
        self.product_id = product_id
        self.customer_name = customer_name

    @staticmethod
    def add_comment(customer_id, product_id, text, rating, images=None):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Insert the comment first
            cursor.execute("""
                INSERT INTO comments (customer_id, product_id, text, rating, created_at)
                VALUES (%s, %s, %s, %s, NOW())
            """, (customer_id, product_id, text, rating))
            
            comment_id = cursor.lastrowid
            
            # If there are images, store them
            if images:
                for image in images:
                    cursor.execute("""
                        INSERT INTO comment_images (comment_id, image_path)
                        VALUES (%s, %s)
                    """, (comment_id, image))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error adding comment: {e}")
            conn.rollback()
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_product_comments(product_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT 
                    c.*,
                    cu.username as customer_name,
                    cu.id as customer_id,
                    cu.profile_image  -- Get the profile image from customer table
                FROM comments c
                INNER JOIN customer cu ON c.customer_id = cu.id
                WHERE c.product_id = %s
                ORDER BY c.created_at DESC
            """, (product_id,))
            
            comments = cursor.fetchall()
            
            # Debug print to verify data
            for comment in comments:
                print(f"Customer: {comment['customer_name']}, Profile Image: {comment['profile_image']}")
            
            return comments
        except Exception as e:
            print(f"Error in get_product_comments: {e}")
            return []
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_average_rating(product_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Get the average rating for this product
            cursor.execute("""
                SELECT COALESCE(AVG(rating), 0) as avg_rating
                FROM comments
                WHERE product_id = %s AND rating IS NOT NULL
            """, (product_id,))
            result = cursor.fetchone()
            return round(float(result[0]), 1) if result[0] else 0
        except Exception as e:
            print(f"Error getting average rating: {e}")
            return 0
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_rating_count(product_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT COUNT(*) 
                FROM comments 
                WHERE product_id = %s AND rating IS NOT NULL
            """, (product_id,))
            result = cursor.fetchone()
            return result[0] if result else 0
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def has_user_commented(customer_id, product_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT COUNT(*) FROM comments
                WHERE customer_id = %s AND product_id = %s
            """, (customer_id, product_id))
            count = cursor.fetchone()[0]
            return count > 0
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_comment(comment_id, text, rating):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE comments
                SET text = %s, rating = %s
                WHERE id = %s
            """, (text, rating, comment_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating comment: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def delete_comment(comment_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                DELETE FROM comments
                WHERE id = %s
            """, (comment_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting comment: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

 
    @staticmethod
    def get_comments_for_product(product_id):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT 
                    c.*,
                    cu.username as customer_name,
                    cu.profile_image
                FROM comments c
                JOIN customer cu ON c.customer_id = cu.id
                WHERE c.product_id = %s
                ORDER BY c.created_at DESC
            """, (product_id,))
            
            comments = cursor.fetchall()
            
            # Process comments
            for comment in comments:
                print(f"Processing comment ID {comment['id']}")  # Debug print
                print(f"Raw images data: {comment['images']}")  # Debug print
                
                if comment['images']:
                    # Split the string and clean the paths
                    images = [img.strip() for img in comment['images'].split(',') if img.strip()]
                    comment['images'] = images
                    print(f"Processed images: {comment['images']}")  # Debug print
                else:
                    comment['images'] = []
                    
            return comments
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_latest_comments(limit=3):
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT 
                    c.*,
                    cu.username as customer_name,
                    cu.profile_image,  # Changed from profile_pic to profile_image
                    p.product_name
                FROM comments c
                JOIN customer cu ON c.customer_id = cu.id
                JOIN product p ON c.product_id = p.id
                ORDER BY c.created_at DESC
                LIMIT %s
            """, (limit,))
            
            comments = cursor.fetchall()
            
            for comment in comments:
                # Convert timestamp to "X days ago" format
                created_at = comment['created_at']
                now = datetime.now()
                delta = now - created_at
                
                if delta.days == 0:
                    if delta.seconds < 3600:
                        time_ago = f"{delta.seconds // 60} minutes ago"
                    else:
                        time_ago = f"{delta.seconds // 3600} hours ago"
                else:
                    time_ago = f"{delta.days} days ago"
                    
                comment['time_ago'] = time_ago
                
            return comments
        finally:
            cursor.close()
            conn.close()