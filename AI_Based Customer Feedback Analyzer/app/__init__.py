from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import extract
from config import DevelopmentConfig

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'


def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from app.routes.auth import auth_bp
    from app.routes.customer import customer_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(customer_bp)
    app.register_blueprint(admin_bp)

    with app.app_context():
        from app.services.ai_service import get_ai_service
        from app.models import MonthlyReport, Feedback
        from datetime import datetime
        from calendar import month_name

        def create_monthly_report():
            today = datetime.utcnow()
            if today.day != 1:
                return
            month = today.month - 1 or 12
            year = today.year if today.month != 1 else today.year - 1
            existing = MonthlyReport.query.filter_by(month=month, year=year).first()
            if existing:
                return
            feedback_items = Feedback.query.filter(
                extract('month', Feedback.created_at) == month,
                extract('year', Feedback.created_at) == year
            ).all()
            ai_service = get_ai_service()
            report_text = ai_service.monthly_insight_report([item.text for item in feedback_items], month, year)
            if report_text:
                report = MonthlyReport(month=month, year=year, summary_text=report_text)
                db.session.add(report)
                db.session.commit()

        scheduler = BackgroundScheduler()
        scheduler.add_job(func=create_monthly_report, trigger='cron', day=1, hour=1, minute=0)
        scheduler.start()

    return app
