from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, make_response
from flask_login import login_required, current_user
from sqlalchemy import extract
from app import db
from app.models import Feedback, User, Issue, MonthlyReport
from app.services.ai_service import get_ai_service

admin_bp = Blueprint('admin', __name__, template_folder='../templates')

def admin_required(f):
    from functools import wraps

    @wraps(f)
    def wrapped(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Administrator access required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)

    return wrapped


@admin_bp.route('/admin')
@login_required
@admin_required
def dashboard():
    total_feedback = Feedback.query.count()
    positive_count = Feedback.query.filter_by(sentiment='Positive').count()
    neutral_count = Feedback.query.filter_by(sentiment='Neutral').count()
    negative_count = Feedback.query.filter_by(sentiment='Negative').count()
    sentiment_dist = {
        'Positive': positive_count,
        'Neutral': neutral_count,
        'Negative': negative_count,
    }
    recent_feedback = Feedback.query.order_by(Feedback.created_at.desc()).limit(8).all()
    return render_template('admin_dashboard.html', total_feedback=total_feedback,
                           sentiment_dist=sentiment_dist, recent_feedback=recent_feedback)


@admin_bp.route('/admin/feedback')
@login_required
@admin_required
def manage_feedback():
    sentiment = request.args.get('sentiment', '')
    keyword = request.args.get('keyword', '').strip()
    query = Feedback.query.join(User)
    if sentiment:
        query = query.filter(Feedback.sentiment == sentiment)
    if keyword:
        query = query.filter(Feedback.text.ilike(f'%{keyword}%'))
    feedback_list = query.order_by(Feedback.created_at.desc()).all()
    return render_template('manage_feedback.html', feedback_list=feedback_list,
                           sentiment=sentiment, keyword=keyword)


@admin_bp.route('/admin/report', methods=['GET', 'POST'])
@login_required
@admin_required
def generate_report():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    feedback_items = []
    report_text = ''
    suggestions = []
    issues = []

    if request.method == 'POST':
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        if not start_date or not end_date:
            flash('Please provide a start and end date.', 'warning')
            return redirect(url_for('admin.generate_report'))

        try:
            start_dt = datetime.fromisoformat(start_date)
            end_dt = datetime.fromisoformat(end_date)
        except ValueError:
            flash('Invalid date format.', 'danger')
            return redirect(url_for('admin.generate_report'))

        feedback_items = Feedback.query.filter(
            Feedback.created_at >= start_dt,
            Feedback.created_at <= end_dt
        ).all()

        ai_service = get_ai_service()
        feedback_texts = [item.text for item in feedback_items]
        extracted = ai_service.extract_common_issues(feedback_texts)
        issues = [issue['issue_text'] for issue in extracted]
        suggestions = ai_service.generate_suggestions(issues)
        report_text = ai_service.monthly_insight_report(feedback_texts, start_dt.month, start_dt.year)

        report = MonthlyReport.query.filter_by(month=start_dt.month, year=start_dt.year).first()
        if not report:
            report = MonthlyReport(month=start_dt.month, year=start_dt.year, summary_text=report_text)
            db.session.add(report)
            db.session.commit()

        for issue_text in issues:
            period_start = start_dt.date()
            period_end = end_dt.date()
            existing = Issue.query.filter_by(issue_text=issue_text, period_start=period_start, period_end=period_end).first()
            if existing:
                existing.frequency += 1
            else:
                db.session.add(Issue(issue_text=issue_text, frequency=1, period_start=period_start, period_end=period_end))
        db.session.commit()

    return render_template('admin_report.html', feedback_items=feedback_items,
                           report_text=report_text, issues=issues, suggestions=suggestions,
                           start_date=start_date, end_date=end_date)


@admin_bp.route('/admin/feedback/<int:feedback_id>')
@login_required
@admin_required
def feedback_detail(feedback_id):
    feedback = Feedback.query.get_or_404(feedback_id)
    return render_template('feedback_detail.html', feedback=feedback)


@admin_bp.route('/admin/report/pdf')
@login_required
@admin_required
def download_report_pdf():
    try:
        from weasyprint import HTML
    except Exception as e:
        flash(f'PDF export not available: {str(e)}. Please install WeasyPrint dependencies.', 'warning')
        return redirect(url_for('admin.generate_report'))

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    if not start_date or not end_date:
        flash('Please specify report dates to download PDF.', 'warning')
        return redirect(url_for('admin.generate_report'))

    try:
        start_dt = datetime.fromisoformat(start_date)
        end_dt = datetime.fromisoformat(end_date)
    except ValueError:
        flash('Invalid date format.', 'danger')
        return redirect(url_for('admin.generate_report'))

    feedback_items = Feedback.query.filter(
        Feedback.created_at >= start_dt,
        Feedback.created_at <= end_dt
    ).all()

    ai_service = get_ai_service()
    feedback_texts = [item.text for item in feedback_items]
    extracted = ai_service.extract_common_issues(feedback_texts)
    issues = [issue['issue_text'] for issue in extracted]
    suggestions = ai_service.generate_suggestions(issues)
    report_text = ai_service.monthly_insight_report(feedback_texts, start_dt.month, start_dt.year)

    html = render_template('report_pdf.html', feedback_items=feedback_items, report_text=report_text,
                           issues=issues, suggestions=suggestions,
                           start_date=start_date, end_date=end_date)
    pdf = HTML(string=html).write_pdf()
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=feedback-report-{start_date}-to-{end_date}.pdf'
    return response

