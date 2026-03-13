from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import current_user
from werkzeug.security import generate_password_hash
from decorators import role_required
from models import db, User, Department, Doctor, Patient, PatientLabRecord

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/dashboard')
@role_required('Admin')
def dashboard():
    total_users    = User.query.count()
    total_depts    = Department.query.count()
    total_patients = Patient.query.count()
    total_labs     = PatientLabRecord.query.count()
    recent_users   = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template('dashboard_admin.html',
        total_users=total_users,
        total_depts=total_depts,
        total_patients=total_patients,
        total_labs=total_labs,
        recent_users=recent_users,
    )


# ── Users CRUD ────────────────────────────────────────────────────────────────
@admin_bp.route('/users')
@role_required('Admin')
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)


@admin_bp.route('/users/add', methods=['GET', 'POST'])
@role_required('Admin')
def add_user():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        role     = request.form.get('role')
        status   = request.form.get('status', 'Active')

        if not username or not password or not role:
            flash('All fields are required.', 'danger')
            return redirect(url_for('admin.add_user'))

        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('admin.add_user'))

        new_user = User(
            username=username,
            password=generate_password_hash(password),
            role=role,
            status=status,
        )
        db.session.add(new_user)
        db.session.commit()
        flash(f'User "{username}" created successfully.', 'success')
        return redirect(url_for('admin.users'))

    return render_template('admin/user_form.html', user=None, action='Add')


@admin_bp.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
@role_required('Admin')
def edit_user(user_id):
    user = db.session.get(User, user_id) or (None)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('admin.users'))

    if request.method == 'POST':
        user.username = request.form.get('username', user.username).strip()
        user.role     = request.form.get('role', user.role)
        user.status   = request.form.get('status', user.status)
        new_pw = request.form.get('password', '').strip()
        if new_pw:
            user.password = generate_password_hash(new_pw)
        db.session.commit()
        flash('User updated successfully.', 'success')
        return redirect(url_for('admin.users'))

    return render_template('admin/user_form.html', user=user, action='Edit')


@admin_bp.route('/users/toggle/<int:user_id>', methods=['POST'])
@role_required('Admin')
def toggle_user(user_id):
    user = db.session.get(User, user_id)
    if user:
        user.status = 'Inactive' if user.status == 'Active' else 'Active'
        db.session.commit()
        flash(f'User "{user.username}" is now {user.status}.', 'info')
    return redirect(url_for('admin.users'))


@admin_bp.route('/users/delete/<int:user_id>', methods=['POST'])
@role_required('Admin')
def delete_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('admin.users'))

    if user.user_id == current_user.user_id:
        flash('You cannot delete your own account.', 'danger')
        return redirect(url_for('admin.users'))

    try:
        db.session.delete(user)
        db.session.commit()
        flash(f'User "{user.username}" deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting user: This user may have related records that prevent deletion.', 'danger')
    
    return redirect(url_for('admin.users'))


# ── Departments CRUD ──────────────────────────────────────────────────────────
@admin_bp.route('/departments')
@role_required('Admin', 'Manager')
def departments():
    depts = Department.query.order_by(Department.name).all()
    return render_template('admin/departments.html', departments=depts)


@admin_bp.route('/departments/add', methods=['GET', 'POST'])
@role_required('Admin')
def add_department():
    doctors = Doctor.query.all()
    if request.method == 'POST':
        name        = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        head_id     = request.form.get('head_doctor_id') or None

        if not name:
            flash('Department name is required.', 'danger')
            return redirect(url_for('admin.add_department'))

        dept = Department(name=name, description=description, head_doctor_id=head_id)
        db.session.add(dept)
        db.session.commit()
        flash(f'Department "{name}" created.', 'success')
        return redirect(url_for('admin.departments'))

    return render_template('admin/dept_form.html', dept=None, doctors=doctors, action='Add')


@admin_bp.route('/departments/edit/<int:dept_id>', methods=['GET', 'POST'])
@role_required('Admin')
def edit_department(dept_id):
    dept    = db.session.get(Department, dept_id)
    doctors = Doctor.query.all()
    if not dept:
        flash('Department not found.', 'danger')
        return redirect(url_for('admin.departments'))

    if request.method == 'POST':
        dept.name           = request.form.get('name', dept.name).strip()
        dept.description    = request.form.get('description', dept.description).strip()
        dept.head_doctor_id = request.form.get('head_doctor_id') or None
        db.session.commit()
        flash('Department updated.', 'success')
        return redirect(url_for('admin.departments'))

    return render_template('admin/dept_form.html', dept=dept, doctors=doctors, action='Edit')


@admin_bp.route('/departments/delete/<int:dept_id>', methods=['POST'])
@role_required('Admin')
def delete_department(dept_id):
    dept = db.session.get(Department, dept_id)
    if dept:
        db.session.delete(dept)
        db.session.commit()
        flash('Department deleted.', 'success')
    return redirect(url_for('admin.departments'))
