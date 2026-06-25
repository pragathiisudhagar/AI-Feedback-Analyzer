from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('customer', 'admin', name='user_roles'), nullable=False, default='customer')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    feedback = db.relationship('Feedback', backref='author', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f"<User {self.email} role={self.role}>"

class Feedback(db.Model):
    __tablename__ = 'feedback'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    rating = db.Column(db.SmallInteger, nullable=False, default=0)
    category = db.Column(db.String(128))
    sentiment = db.Column(db.String(32))
    sentiment_confidence = db.Column(db.Numeric(5, 4))
    ai_summary = db.Column(db.String(512))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self):
        return f"<Feedback {self.id} user={self.user_id} sentiment={self.sentiment}>"

class Issue(db.Model):
    __tablename__ = 'issues'

    id = db.Column(db.Integer, primary_key=True)
    issue_text = db.Column(db.String(255), nullable=False)
    frequency = db.Column(db.Integer, nullable=False, default=0)
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('issue_text', 'period_start', 'period_end', name='issue_period_unique'),
    )

    def __repr__(self):
        return f"<Issue {self.issue_text} freq={self.frequency}>"

class MonthlyReport(db.Model):
    __tablename__ = 'monthly_reports'

    id = db.Column(db.Integer, primary_key=True)
    month = db.Column(db.SmallInteger, nullable=False)
    year = db.Column(db.SmallInteger, nullable=False)
    summary_text = db.Column(db.Text, nullable=False)
    generated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('month', 'year', name='month_year_unique'),
    )

    def __repr__(self):
        return f"<MonthlyReport {self.month}/{self.year}>"
