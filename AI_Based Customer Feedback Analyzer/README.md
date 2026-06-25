# AI-Based Customer Feedback Analyzer

## Overview
A Flask web app for customer feedback submission, AI sentiment analysis, and admin reporting.

## Features
- Customer registration and login
- Feedback submission with rating/category
- AI sentiment analysis and summary
- Admin dashboard with filters and report generation
- PDF export for reports
- MySQL database with SQLAlchemy ORM and Flask-Migrate

## Setup
1. Create a Python virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and configure:
   ```bash
   copy .env.example .env
   ```
4. Create MySQL database and user matching `.env`.
5. Initialize database migrations:
   ```bash
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   ```
6. Run the app:
   ```bash
   python run.py
   ```

## Docker
Build and run with Docker Compose:
```bash
docker compose up --build
```

## API Routes
- `GET /register` — registration page
- `POST /register` — create customer account
- `GET /login` — login page
- `POST /login` — authenticate user
- `GET /logout` — sign out
- `GET /` — customer dashboard
- `GET /feedback/new` — submit feedback form
- `POST /feedback/new` — submit feedback
- `GET /admin` — admin dashboard
- `GET /admin/feedback` — list feedback
- `GET /admin/report` — report page
- `POST /admin/report` — generate report
- `GET /admin/feedback/<id>` — detail view
- `GET /admin/report/pdf` — download PDF

## Notes
- Set `AI_PROVIDER` to `openai` or `gemini`.
- Ensure `OPENAI_API_KEY` or `GEMINI_API_KEY` is present.
