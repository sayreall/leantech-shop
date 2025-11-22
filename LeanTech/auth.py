from flask import Blueprint, render_template, request, flash, redirect, url_for, g, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from .models import Customer, Cart, Wishlist
from flask import current_app
from flask_mail import Message
from . import mail
import random
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from google_auth_oauthlib.flow import Flow
from google.oauth2 import id_token
from google.auth.transport import requests
import os
import pathlib
import json
from oauthlib.oauth2 import WebApplicationClient
import requests

auth = Blueprint('auth', __name__)

# Configure Google OAuth
GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID')
GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET')
GOOGLE_DISCOVERY_URL = "https://accounts.google.com/.well-known/openid-configuration"

# OAuth2 client setup
client = WebApplicationClient(GOOGLE_CLIENT_ID)

@auth.route('/my-account', methods=['GET', 'POST'])
def relog():
    if current_user.is_authenticated:
        g.cart_count = Cart.get_cart_item_count(current_user.id)
        g.wishlist_count = Wishlist.get_wishlist_count(current_user.id)
        return render_template('accountsettings.html')

    if request.method == 'POST':
        form_id = request.form['form_id']

        if form_id == "Login":
            email = request.form.get('email')
            password = request.form.get('password')

            user = Customer.get_by_email(email)

            if user and Customer.verify_password(user.password_hash, password):
                login_user(user)
                return redirect(url_for('auth.relog'))
            else:
                flash('Incorrect Email or Password', category='error')

        elif form_id == "Register":
            username = request.form.get('username')
            email = request.form.get('email')
            password = request.form.get('password')

            if '@' not in email:
                flash('Error: Please provide a valid email address.', category='error')
            else:
                if Customer.get_by_email(email):
                    flash('Email already registered', category='error')
                elif Customer.get_by_username(username):
                    flash('Username already taken', category='error')
                else:
                    new_user = Customer.create_customer(email, username, password)
                    login_user(new_user)
                    flash('Account created successfully', category='success')
                    return redirect(url_for('auth.relog'))

    return render_template('login.html')

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', category='success')
    return redirect(url_for('auth.relog'))

@auth.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        
        if not email:
            flash('Please enter an email address.', 'error')
            return redirect(url_for('auth.forgot_password'))
        
        user = Customer.get_by_email(email)
        if user:
            otp = Customer.initiate_password_reset(email)
            if otp:
                reset_link = url_for('auth.reset_password', 
                                   email=email, 
                                   token=otp, 
                                   _external=True)
                
                # Send email
                msg = Message(
                    'Password Reset Request',
                    recipients=[email]
                )
                
                msg.html = f'''
                <h2>Password Reset Request</h2>
                <p>To reset your password, you can either:</p>
                
                <p>1. Click the link below:</p>
                <p><a href="{reset_link}"style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Reset Password</a></p>
                
                <p>2. Or use the following OTP code:</p>
                <h1>{otp}</h1>
                
                <p>This link and OTP will expire in 15 minutes.</p>
                '''
                
                mail.send(msg)
                flash('Password reset instructions have been sent to your email.', 'success')
                return redirect(url_for('auth.relog'))
            
        flash('No account found with that email address.', 'error')
    return render_template('forgot_password.html')

@auth.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    email = request.args.get('email')
    token = request.args.get('token')
    
    if request.method == 'POST':
        otp = request.form.get('otp')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        email = request.form.get('email')
        
        if not all([otp, new_password, confirm_password, email]):
            flash('Please fill in all fields.', 'error')
            return redirect(url_for('auth.reset_password', email=email))
        
        if new_password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('auth.reset_password', email=email))
            
        if Customer.reset_password(email, otp, new_password):
            flash('Your password has been reset successfully.', 'success')
            return redirect(url_for('auth.relog'))
        else:
            flash('Invalid or expired OTP.', 'error')
            
    return render_template('reset_password.html', email=email, token=token)

@auth.route('/login/google')
def google_login():
    try:
        # Get Google's OAuth2 configuration
        google_config = requests.get(GOOGLE_DISCOVERY_URL).json()
        authorization_endpoint = google_config["authorization_endpoint"]

        # Prepare the redirect URI
        redirect_uri = url_for('auth.google_callback', _external=True)
        print(f"Redirect URI: {redirect_uri}")  # Debug print

        # Generate Google login URL
        request_uri = client.prepare_request_uri(
            authorization_endpoint,
            redirect_uri=redirect_uri,
            scope=["openid", "email", "profile"]
        )
        
        return redirect(request_uri)
    except Exception as e:
        print(f"Google Login Error: {str(e)}")  # Debug print
        flash('Failed to initialize Google login.', 'error')
        return redirect(url_for('auth.relog'))

@auth.route('/callback/google')
def google_callback():
    try:
        # Get Google's OAuth2 configuration
        google_config = requests.get(GOOGLE_DISCOVERY_URL).json()
        token_endpoint = google_config["token_endpoint"]
        userinfo_endpoint = google_config["userinfo_endpoint"]

        # Get authorization code from request
        code = request.args.get('code')
        redirect_uri = url_for('auth.google_callback', _external=True)

        # Prepare token request
        token_url, headers, body = client.prepare_token_request(
            token_endpoint,
            authorization_response=request.url,
            redirect_url=redirect_uri,
            code=code
        )

        # Get tokens
        token_response = requests.post(
            token_url,
            headers=headers,
            data=body,
            auth=(GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET),
        )

        # Parse token response
        client.parse_request_body_response(token_response.text)

        # Get user info
        uri, headers, body = client.add_token(userinfo_endpoint)
        userinfo = requests.get(uri, headers=headers).json()

        # Get user email
        email = userinfo.get('email')
        if not email:
            flash('Could not get email from Google.', 'error')
            return redirect(url_for('auth.relog'))

        # Get or create user
        user = Customer.get_by_email(email)
        if not user:
            username = userinfo.get('name', '').replace(' ', '_').lower() or email.split('@')[0]
            success = Customer.create_user(
                username=username,
                email=email,
                is_google_user=True
            )
            if success:
                user = Customer.get_by_email(email)
            else:
                flash('Failed to create account.', 'error')
                return redirect(url_for('auth.relog'))

        # Login user
        login_user(user)
        flash('Successfully logged in with Google!', 'success')
        return redirect(url_for('views.home'))

    except Exception as e:
        print(f"Google Callback Error: {str(e)}")  # Debug print
        flash('Failed to authenticate with Google.', 'error')
        return redirect(url_for('auth.relog'))


