from functools import wraps
from flask import abort
from flask_login import login_required, current_user

def role_required(*roles):
    """Restrict access to one or more roles. Usage: @role_required('Admin', 'Manager')"""
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return f(*args, **kwargs)
        return decorated
    return decorator
