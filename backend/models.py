from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    reports = db.relationship('Report', backref='owner', lazy=True)

class Report(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    file_name = db.Column(db.String(255), nullable=False)
    patient_name = db.Column(db.String(200), default="Not detected")
    report_type = db.Column(db.String(100), default="General Health")
    summary = db.Column(db.Text, nullable=False)
    condition = db.Column(db.String(50), default="Stable")
    recommended_food = db.Column(db.Text, default="N/A")
    avoid_food = db.Column(db.Text, default="N/A")
    language = db.Column(db.String(20), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
