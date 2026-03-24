"""
Custom decorators for DevMate application
"""
from functools import wraps
from flask import jsonify
from flask_login import current_user


def login_required_json(f):
    """Decorator to require login for JSON endpoints"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            return jsonify({'error': 'Authentication required'}), 401
        # Add admin check logic here if needed
        return f(*args, **kwargs)
    return decorated_function

