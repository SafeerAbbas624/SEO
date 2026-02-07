from flask import Blueprint, request, jsonify, session
import os

bp = Blueprint('auth', __name__, url_prefix='/api/auth')

# Hardcoded credentials from environment
AUTH_EMAIL = os.getenv('AUTH_EMAIL', 'safeerabbas.624@gmail.com')
AUTH_PASSWORD = os.getenv('AUTH_PASSWORD', 'password123')

@bp.route('/signin', methods=['POST'])
def signin():
    """
    Sign in endpoint with hardcoded credentials
    """
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        password = data.get('password', '')

        # Debug logging
        print(f"DEBUG: Received email: '{email}'")
        print(f"DEBUG: Received password: '{password}'")
        print(f"DEBUG: Expected email: '{AUTH_EMAIL}'")
        print(f"DEBUG: Expected password: '{AUTH_PASSWORD}'")
        print(f"DEBUG: Email match: {email == AUTH_EMAIL}")
        print(f"DEBUG: Password match: {password == AUTH_PASSWORD}")

        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400

        # Check credentials
        if email == AUTH_EMAIL and password == AUTH_PASSWORD:
            # Set session
            session['authenticated'] = True
            session['user_email'] = email

            return jsonify({
                'success': True,
                'message': 'Authentication successful',
                'user': {'email': email}
            }), 200
        else:
            return jsonify({'error': 'Invalid credentials'}), 401

    except Exception as e:
        print(f"DEBUG: Exception occurred: {str(e)}")
        return jsonify({'error': str(e)}), 500

@bp.route('/signout', methods=['POST'])
def signout():
    """
    Sign out endpoint
    """
    try:
        session.clear()
        return jsonify({'success': True, 'message': 'Signed out successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/check', methods=['GET'])
def check_auth():
    """
    Check if user is authenticated
    """
    try:
        if session.get('authenticated'):
            return jsonify({
                'authenticated': True,
                'user': {'email': session.get('user_email')}
            }), 200
        else:
            return jsonify({'authenticated': False}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

