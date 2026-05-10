from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Tạo đối tượng db
db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    student_class = db.Column(db.String(80))
    role = db.Column(db.String(20), nullable=False)  # 'admin' hoặc 'student'
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def __repr__(self):
        return f'<User {self.username}>'

class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    activity_date = db.Column(db.DateTime)
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(200))
    max_participants = db.Column(db.Integer, default=100)
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    def __repr__(self):
        return f'<Activity {self.name}>'

class Registration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    activity_id = db.Column(db.Integer, db.ForeignKey('activity.id'), nullable=False)
    attended = db.Column(db.Boolean, default=False, nullable=False)
    status = db.Column(db.String(20), default='registered')  # 'registered' hoặc 'cancelled'
    cancel_reason = db.Column(db.Text)
    registered_at = db.Column(db.DateTime, default=datetime.now)
    cancelled_at = db.Column(db.DateTime)
    
    user = db.relationship('User', backref='registrations')
    activity = db.relationship('Activity', backref='registrations')
    
    def __repr__(self):
        return f'<Registration {self.id}>'
