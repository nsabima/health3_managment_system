from flask import Blueprint, render_template, redirect, url_for, request, flash
from decorators import role_required
from models import db, PatientLabRecord, Patient, LabTestCatalog

lab_bp = Blueprint('lab', __name__)


@lab_bp.route('/dashboard')
@role_required('Lab_Manager', 'Admin')
def dashboard():
    total_records  = PatientLabRecord.query.count()
    pending_count  = PatientLabRecord.query.filter_by(result='Pending').count()
    positive_count = PatientLabRecord.query.filter_by(result='Positive').count()
    negative_count = PatientLabRecord.query.filter_by(result='Negative').count()
    recent_records = (PatientLabRecord.query
                      .order_by(PatientLabRecord.requested_at.desc())
                      .limit(10).all())
    return render_template('dashboard_lab_manager.html',
        total_records=total_records,
        pending_count=pending_count,
        positive_count=positive_count,
        negative_count=negative_count,
        recent_records=recent_records,
    )


@lab_bp.route('/records')
@role_required('Lab_Manager', 'Admin')
def lab_records():
    status_filter = request.args.get('status', 'all')
    query = PatientLabRecord.query

    if status_filter in ('Pending', 'Positive', 'Negative'):
        query = query.filter_by(result=status_filter)

    records = query.order_by(PatientLabRecord.requested_at.desc()).all()
    return render_template('lab/lab_records.html', records=records, status_filter=status_filter)


@lab_bp.route('/records/update/<int:record_id>', methods=['GET', 'POST'])
@role_required('Lab_Manager', 'Admin')
def update_result(record_id):
    record = db.session.get(PatientLabRecord, record_id)
    if not record:
        flash('Lab record not found.', 'danger')
        return redirect(url_for('lab.lab_records'))

    if request.method == 'POST':
        new_result = request.form.get('result')
        notes      = request.form.get('notes', '').strip()

        if new_result not in ('Positive', 'Negative', 'Pending'):
            flash('Invalid result value.', 'danger')
            return redirect(url_for('lab.update_result', record_id=record_id))

        record.result = new_result
        record.notes  = notes
        db.session.commit()
        flash(f'Lab record #{record_id} updated to "{new_result}".', 'success')
        return redirect(url_for('lab.lab_records'))

    return render_template('lab/update_result.html', record=record)


@lab_bp.route('/records/delete/<int:record_id>', methods=['POST'])
@role_required('Admin')
def delete_record(record_id):
    record = db.session.get(PatientLabRecord, record_id)
    if not record:
        flash('Lab record not found.', 'danger')
        return redirect(url_for('lab.lab_records'))

    try:
        db.session.delete(record)
        db.session.commit()
        flash(f'Lab record #{record_id} deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting record: {str(e)}', 'danger')

    return redirect(url_for('lab.lab_records'))
