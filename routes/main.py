from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

main_bp = Blueprint('main', __name__)

ROLE_DASHBOARD = {
    'Admin':       'admin.dashboard',
    'Manager':     'manager.dashboard',
    'Doctor':      'doctor.dashboard',
    'Lab_Manager': 'lab.dashboard',
}


@main_bp.route('/')
def index():
    return render_template('index.html')


@main_bp.route('/dashboard')
@login_required
def dashboard():
    target = ROLE_DASHBOARD.get(current_user.role)
    if target:
        return redirect(url_for(target))
    return redirect(url_for('main.index'))


@main_bp.app_errorhandler(403)
def forbidden(e):
    return render_template('errors/403.html'), 403


@main_bp.app_errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404
