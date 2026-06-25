from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Feedback
from app.services.ai_service import get_ai_service

customer_bp = Blueprint('customer', __name__, template_folder='../templates')

def customer_required(f):
    from functools import wraps

    @wraps(f)
    def wrapped(*args, **kwargs):
        if current_user.role != 'customer':
            flash('Access restricted to customers.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)

    return wrapped


@customer_bp.route('/')
@login_required
def dashboard():
    if current_user.role == 'admin':
        return redirect(url_for('admin.dashboard'))
    feedback_items = Feedback.query.filter_by(user_id=current_user.id).order_by(Feedback.created_at.desc()).all()
    return render_template('customer_dashboard.html', feedback_items=feedback_items)


@customer_bp.route('/feedback/new', methods=['GET', 'POST'])
@login_required
@customer_required
def submit_feedback():
    if request.method == 'POST':
        text = request.form.get('text', '').strip()
        category = request.form.get('category', '').strip()
        rating = request.form.get('rating', 0)

        try:
            rating = int(rating)
        except ValueError:
            rating = 0

        if not text:
            flash('Feedback text cannot be empty.', 'warning')
            return render_template('submit_feedback.html')

        ai_service = get_ai_service()
        analysis = ai_service.sentiment_analysis(text)
        summary = ai_service.summarize_feedback(text)

        feedback = Feedback(
            user_id=current_user.id,
            text=text,
            category=category,
            rating=rating,
            sentiment=analysis.get('label'),
            sentiment_confidence=analysis.get('confidence'),
            ai_summary=summary,
            created_at=datetime.utcnow()
        )
        db.session.add(feedback)
        db.session.commit()

        flash('Feedback submitted successfully. Sentiment: %s' % analysis.get('label'), 'success')
        return redirect(url_for('customer.dashboard'))

    return render_template('submit_feedback.html')
