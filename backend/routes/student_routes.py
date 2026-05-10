from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from models import db, User, Activity, Registration
from datetime import datetime

student_bp = Blueprint('student', __name__)

# Kiểm tra đăng nhập sinh viên
def check_student_login():
    if 'student_id' not in session:
        return False
    user = User.query.get(session['student_id'])
    if not user or user.role != 'student':
        return False
    return True

# Màn hình trang chủ sinh viên
@student_bp.route('/')
def homepage():
    activities = Activity.query.all()
    return render_template('student/homepage.html', activities=activities)

# Màn hình chi tiết hoạt động
@student_bp.route('/activity/<int:activity_id>')
def activity_details(activity_id):
    activity = Activity.query.get_or_404(activity_id)
    is_registered = False
    
    if 'student_id' in session:
        registration = Registration.query.filter_by(
            user_id=session['student_id'],
            activity_id=activity_id,
            status='registered'
        ).first()
        is_registered = registration is not None
    
    return render_template('student/activity_details.html', activity=activity, is_registered=is_registered)

# Màn hình form đăng nhập
@student_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username, role='student').first()
        
        if user and user.password == password:
            session['student_id'] = user.id
            session['student_name'] = user.full_name
            return redirect(request.args.get('next') or url_for('student.homepage'))
        else:
            flash('Tên đăng nhập hoặc mật khẩu không đúng!', 'error')
            return redirect(url_for('student.login'))
    
    return render_template('student/login.html')

# Đăng xuất
@student_bp.route('/logout')
def logout():
    session.pop('student_id', None)
    session.pop('student_name', None)
    return redirect(url_for('student.homepage'))

# Màn hình form đăng ký
@student_bp.route('/activity/<int:activity_id>/register', methods=['GET', 'POST'])
def register(activity_id):
    if not check_student_login():
        return redirect(url_for('student.login', next=url_for('student.register', activity_id=activity_id)))
    
    activity = Activity.query.get_or_404(activity_id)
    
    # Kiểm tra đã đăng ký chưa
    existing_registration = Registration.query.filter_by(
        user_id=session['student_id'],
        activity_id=activity_id,
        status='registered'
    ).first()
    
    if existing_registration:
        flash('Bạn đã đăng ký hoạt động này rồi!', 'error')
        return redirect(url_for('student.activity_details', activity_id=activity_id))
    
    # Kiểm tra số lượng người tham gia
    current_participants = Registration.query.filter_by(
        activity_id=activity_id,
        status='registered'
    ).count()
    
    if current_participants >= activity.max_participants:
        flash('Hoạt động đã đầy!', 'error')
        return redirect(url_for('student.activity_details', activity_id=activity_id))
    
    if request.method == 'POST':
        new_registration = Registration(
            user_id=session['student_id'],
            activity_id=activity_id,
            status='registered'
        )
        db.session.add(new_registration)
        db.session.commit()
        
        flash('Đăng ký thành công!', 'success')
        return redirect(url_for('student.registration_success', activity_id=activity_id))
    
    return render_template('student/register.html', activity=activity)

# Màn hình thông báo đăng ký thành công
@student_bp.route('/activity/<int:activity_id>/success')
def registration_success(activity_id):
    if not check_student_login():
        return redirect(url_for('student.login'))
    
    activity = Activity.query.get_or_404(activity_id)
    return render_template('student/registration_success.html', activity=activity)

# Màn hình form hủy đăng ký
@student_bp.route('/activity/<int:activity_id>/cancel', methods=['GET', 'POST'])
def cancel_registration(activity_id):
    if not check_student_login():
        return redirect(url_for('student.login'))
    
    activity = Activity.query.get_or_404(activity_id)
    registration = Registration.query.filter_by(
        user_id=session['student_id'],
        activity_id=activity_id,
        status='registered'
    ).first_or_404()
    
    if request.method == 'POST':
        cancel_reason = request.form.get('cancel_reason')
        registration.status = 'cancelled'
        registration.cancel_reason = cancel_reason
        registration.cancelled_at = datetime.now()
        db.session.commit()
        
        flash('Hủy đăng ký thành công!', 'success')
        return redirect(url_for('student.cancel_success', activity_id=activity_id))
    
    return render_template('student/cancel_registration.html', activity=activity, registration=registration)

# Màn hình thông báo hủy đăng ký thành công
@student_bp.route('/activity/<int:activity_id>/cancel/success')
def cancel_success(activity_id):
    if not check_student_login():
        return redirect(url_for('student.login'))
    
    activity = Activity.query.get_or_404(activity_id)
    return render_template('student/cancel_success.html', activity=activity)

# Màn hình lịch sử đăng ký
@student_bp.route('/history')
def history():
    if not check_student_login():
        return redirect(url_for('student.login'))
    
    registrations = Registration.query.filter_by(user_id=session['student_id']).all()
    return render_template('student/history.html', registrations=registrations)
