from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from models import db, User, Activity, Registration
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

# Kiểm tra đăng nhập admin
def check_admin_login():
    if 'admin_id' not in session:
        return False
    user = User.query.get(session['admin_id'])
    if not user or user.role != 'admin':
        return False
    return True

# Màn hình đăng nhập Admin
@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username, role='admin').first()
        
        if user and user.password == password:
            session['admin_id'] = user.id
            return redirect(url_for('admin.dashboard'))
        else:
            flash('Tên đăng nhập hoặc mật khẩu không đúng!', 'error')
            return redirect(url_for('admin.login'))
    
    return render_template('admin/login.html')

# Dashboard Admin
@admin_bp.route('/dashboard')
def dashboard():
    if not check_admin_login():
        return redirect(url_for('admin.login'))
    
    total_students = User.query.filter_by(role='student').count()
    total_activities = Activity.query.count()
    total_registrations = Registration.query.filter_by(status='registered').count()
    
    return render_template('admin/dashboard.html', 
                         total_students=total_students,
                         total_activities=total_activities,
                         total_registrations=total_registrations)

# Đăng xuất
@admin_bp.route('/logout')
def logout():
    session.pop('admin_id', None)
    return redirect(url_for('admin.login'))

# Quản lý người dùng
@admin_bp.route('/users')
def users():
    if not check_admin_login():
        return redirect(url_for('admin.login'))
    
    students = User.query.filter_by(role='student').all()
    return render_template('admin/users.html', students=students)

# Mở tài khoản sinh viên
@admin_bp.route('/users/create', methods=['GET', 'POST'])
def create_student():
    if not check_admin_login():
        return redirect(url_for('admin.login'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        student_class = (request.form.get('student_class') or '').strip() or None
        
        # Kiểm tra username đã tồn tại chưa
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Tên đăng nhập đã tồn tại!', 'error')
            return redirect(url_for('admin.create_student'))
        
        new_student = User(
            username=username,
            password=password,
            full_name=full_name,
            student_class=student_class,
            role='student'
        )
        db.session.add(new_student)
        db.session.commit()
        
        flash('Tạo tài khoản sinh viên thành công!', 'success')
        return redirect(url_for('admin.users'))
    
    return render_template('admin/create_student.html')

# Danh sách sinh viên
@admin_bp.route('/users/list')
def student_list():
    if not check_admin_login():
        return redirect(url_for('admin.login'))
    
    students = User.query.filter_by(role='student').all()
    return render_template('admin/student_list.html', students=students)

# Quản lý hoạt động ngoại khóa
@admin_bp.route('/activities')
def activities():
    if not check_admin_login():
        return redirect(url_for('admin.login'))
    
    activities = Activity.query.all()
    return render_template('admin/activities.html', activities=activities)

# Tạo mới hoạt động
@admin_bp.route('/activities/create', methods=['GET', 'POST'])
def create_activity():
    if not check_admin_login():
        return redirect(url_for('admin.login'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        activity_date = datetime.strptime(request.form.get('activity_date'), '%Y-%m-%dT%H:%M')
        start_date = datetime.strptime(request.form.get('start_date'), '%Y-%m-%dT%H:%M')
        end_date = datetime.strptime(request.form.get('end_date'), '%Y-%m-%dT%H:%M')
        location = request.form.get('location')
        max_participants = int(request.form.get('max_participants', 100))
        
        new_activity = Activity(
            name=name,
            description=description,
            activity_date=activity_date,
            start_date=start_date,
            end_date=end_date,
            location=location,
            max_participants=max_participants
        )
        db.session.add(new_activity)
        db.session.commit()
        
        flash('Tạo hoạt động thành công!', 'success')
        return redirect(url_for('admin.activities'))
    
    return render_template('admin/create_activity.html')

# Sửa hoạt động
@admin_bp.route('/activities/<int:activity_id>/edit', methods=['GET', 'POST'])
def edit_activity(activity_id):
    if not check_admin_login():
        return redirect(url_for('admin.login'))
    
    activity = Activity.query.get_or_404(activity_id)
    
    if request.method == 'POST':
        activity.name = request.form.get('name')
        activity.description = request.form.get('description')
        activity.activity_date = datetime.strptime(request.form.get('activity_date'), '%Y-%m-%dT%H:%M')
        activity.start_date = datetime.strptime(request.form.get('start_date'), '%Y-%m-%dT%H:%M')
        activity.end_date = datetime.strptime(request.form.get('end_date'), '%Y-%m-%dT%H:%M')
        activity.location = request.form.get('location')
        activity.max_participants = int(request.form.get('max_participants', 100))
        
        db.session.commit()
        flash('Cập nhật hoạt động thành công!', 'success')
        return redirect(url_for('admin.activities'))
    
    return render_template('admin/edit_activity.html', activity=activity)

# Xóa hoạt động
@admin_bp.route('/activities/<int:activity_id>/delete', methods=['POST'])
def delete_activity(activity_id):
    if not check_admin_login():
        return redirect(url_for('admin.login'))
    
    activity = Activity.query.get_or_404(activity_id)
    db.session.delete(activity)
    db.session.commit()
    
    flash('Xóa hoạt động thành công!', 'success')
    return redirect(url_for('admin.activities'))

# Xem danh sách sinh viên tham gia
@admin_bp.route('/activities/<int:activity_id>/participants')
def view_participants(activity_id):
    if not check_admin_login():
        return redirect(url_for('admin.login'))
    
    activity = Activity.query.get_or_404(activity_id)
    registrations = Registration.query.filter_by(activity_id=activity_id, status='registered').all()
    
    return render_template('admin/participants.html', activity=activity, registrations=registrations)


# Cập nhật điểm danh (đã tham gia hoạt động hay chưa)
@admin_bp.route(
    '/activities/<int:activity_id>/registrations/<int:registration_id>/attendance',
    methods=['POST'],
)
def set_registration_attendance(activity_id, registration_id):
    if not check_admin_login():
        return redirect(url_for('admin.login'))

    reg = Registration.query.get_or_404(registration_id)
    if reg.activity_id != activity_id:
        abort(404)

    reg.attended = request.form.get('attended') == '1'
    db.session.commit()
    flash('Đã cập nhật điểm danh.', 'success')
    return redirect(url_for('admin.view_participants', activity_id=activity_id))
