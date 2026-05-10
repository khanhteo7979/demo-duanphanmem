from flask import Flask, redirect, url_for
from datetime import datetime
import os
import json
from sqlalchemy import inspect, text

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
template_path = os.path.join(BASE_DIR, 'frontend', 'templates')
static_path = os.path.join(BASE_DIR, 'frontend', 'static')


def _optional_debug_log(location, message, data, hypothesis_id):
    """Ghi log tùy chọn khi bật DEBUG_LOGGING=1 (tránh đường dẫn cứng Windows)."""
    if not os.environ.get('DEBUG_LOGGING'):
        return
    log_path = os.path.join(BASE_DIR, '.cursor', 'debug.log')
    try:
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        payload = {
            'hypothesisId': hypothesis_id,
            'location': location,
            'message': message,
            'data': data,
            'timestamp': int(datetime.now().timestamp() * 1000),
        }
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(json.dumps(payload, ensure_ascii=False) + '\n')
    except Exception:
        pass


# Thư mục instance chứa SQLite khi không dùng DATABASE_URL
os.makedirs(os.path.join(BASE_DIR, 'instance'), exist_ok=True)
_sqlite_abs = os.path.join(BASE_DIR, 'instance', 'hoatdong.db')
_default_sqlite = 'sqlite:///' + os.path.abspath(_sqlite_abs).replace('\\', '/')

_database_url = os.environ.get('DATABASE_URL', _default_sqlite)
# Render Postgres dùng scheme postgres://; SQLAlchemy 2 cần postgresql://
if _database_url.startswith('postgres://'):
    _database_url = _database_url.replace('postgres://', 'postgresql://', 1)

_is_render = bool(os.environ.get('RENDER'))
_secret = os.environ.get('SECRET_KEY')
if _is_render and not _secret:
    raise RuntimeError('SECRET_KEY bắt buộc trên Render (đặt trong Environment).')

app = Flask(
    __name__,
    template_folder=template_path,
    static_folder=static_path,
    instance_path=os.path.join(BASE_DIR, 'instance'),
)
app.config['SECRET_KEY'] = _secret or 'dev-only-khong-dung-cho-production'
app.config['SQLALCHEMY_DATABASE_URI'] = _database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

if _is_render:
    app.config['SESSION_COOKIE_SECURE'] = True
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

_optional_debug_log('app.py:init', 'Flask app paths', {
    'BASE_DIR': BASE_DIR,
    'template_path': template_path,
    'static_exists': os.path.exists(static_path),
}, 'C')

try:
    from models import db, User, Activity, Registration

    db.init_app(app)
    _optional_debug_log('app.py:models', 'Models imported', {'success': True}, 'E')
except Exception as e:
    _optional_debug_log('app.py:models', 'Models import failed', {'error': str(e)}, 'E')
    raise

try:
    from routes.admin_routes import admin_bp
    from routes.student_routes import student_bp

    _optional_debug_log('app.py:routes', 'Routes imported', {}, 'E')
except Exception as e:
    _optional_debug_log('app.py:routes', 'Routes import failed', {'error': str(e)}, 'E')
    raise

app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(student_bp, url_prefix='/student')


@app.route('/')
def index():
    _optional_debug_log('app.py:index', 'Index accessed', {}, 'B')
    return redirect(url_for('student.homepage'))


def ensure_activity_date_column():
    dialect = db.engine.dialect.name
    col_sql = 'DATETIME' if dialect == 'sqlite' else 'TIMESTAMP'
    inspector = inspect(db.engine)
    if Activity.__tablename__ not in inspector.get_table_names():
        return
    cols = {c['name'] for c in inspector.get_columns(Activity.__tablename__)}
    if 'activity_date' not in cols:
        db.session.execute(text(f'ALTER TABLE {Activity.__tablename__} ADD COLUMN activity_date {col_sql}'))
        db.session.commit()


def ensure_user_student_class_column():
    tn = User.__tablename__
    inspector = inspect(db.engine)
    if tn not in inspector.get_table_names():
        return
    cols = {c['name'] for c in inspector.get_columns(tn)}
    if 'student_class' not in cols:
        db.session.execute(text(f'ALTER TABLE {tn} ADD COLUMN student_class VARCHAR(80)'))
        db.session.commit()


def ensure_registration_attended_column():
    dialect = db.engine.dialect.name
    inspector = inspect(db.engine)
    if Registration.__tablename__ not in inspector.get_table_names():
        return
    cols = {c['name'] for c in inspector.get_columns(Registration.__tablename__)}
    if 'attended' not in cols:
        if dialect == 'postgresql':
            stmt = text(
                f'ALTER TABLE {Registration.__tablename__} '
                'ADD COLUMN attended BOOLEAN NOT NULL DEFAULT false'
            )
        else:
            stmt = text(
                f'ALTER TABLE {Registration.__tablename__} '
                'ADD COLUMN attended INTEGER NOT NULL DEFAULT 0'
            )
        db.session.execute(stmt)
        db.session.commit()


def seed_default_admin():
    if User.query.filter_by(username='admin', role='admin').first():
        return
    password = os.environ.get('ADMIN_SEED_PASSWORD', 'admin123')
    db.session.add(
        User(username='admin', password=password, full_name='Administrator', role='admin')
    )
    db.session.commit()


with app.app_context():
    db.create_all()
    ensure_activity_date_column()
    ensure_user_student_class_column()
    ensure_registration_attended_column()
    seed_default_admin()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=not _is_render, host='0.0.0.0', port=port)
