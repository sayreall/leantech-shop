from flask import Flask, request, session, render_template
from mysql.connector import connect, Error
from flask_login import LoginManager
from flask_mail import Mail
from .models import Customer, VisitorLog, Comment 
import os
import uuid
from .admin import admin, init_app
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create mail instance at module level
mail = Mail()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'fallback-secret-key')
    app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'product_pic')
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'static/uploads/comments'), exist_ok=True)

    # Initialize Flask-Mail
    app.config.update(
    MAIL_SERVER='smtp.gmail.com',
    MAIL_PORT=587,
    MAIL_USE_TLS=True,
    MAIL_USERNAME=os.environ.get('MAIL_USERNAME', 'leantech.help@gmail.com'),
    MAIL_PASSWORD=os.environ.get('MAIL_PASSWORD'),
    MAIL_DEFAULT_SENDER=('LeanTech Support', os.environ.get('MAIL_USERNAME', 'leantech.help@gmail.com'))
    )
    mail.init_app(app)  # Initialize the mail instance

    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.login_view = 'auth.relog'
    login_manager.init_app(app)

    # Add these to your config
    app.config.update(
        GOOGLE_CLIENT_ID=os.environ.get('GOOGLE_CLIENT_ID'),
        GOOGLE_CLIENT_SECRET=os.environ.get('GOOGLE_CLIENT_SECRET'),
        GOOGLE_REDIRECT_URI='http://localhost:5000/callback/google'
    )

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('500.html'), 500


    from .models import Customer  # Import Customer model
    
    @login_manager.user_loader
    def load_user(user_id):
        return Customer.get_by_id(int(user_id))

    from .views import views
    from .auth import auth
    from .seller import seller
    from .admin import admin
    from .messages import messages

    app.register_blueprint(views, url_prefix='/')
    app.register_blueprint(auth, url_prefix='/')
    app.register_blueprint(seller, url_prefix='/')
    app.register_blueprint(admin, url_prefix='/')
    app.register_blueprint(messages, url_prefix='/')
    init_app(app)

    @app.before_request
    def track_visitor():
        # Skip tracking for static files and certain endpoints if needed
        if request.endpoint and 'static' in request.endpoint:
            return
        
        # Get or create session ID
        if 'visitor_id' not in session:
            session['visitor_id'] = str(uuid.uuid4())
        
        # Log the visit
        VisitorLog.log_visit(
            visitor_ip=request.remote_addr,
            page_visited=request.path,
            user_agent=request.user_agent.string,
            session_id=session['visitor_id']
        )

    @app.context_processor
    def utility_processor():
        def get_latest_comments():
            return Comment.get_latest_comments()
        return dict(get_latest_comments=get_latest_comments)

    return app

