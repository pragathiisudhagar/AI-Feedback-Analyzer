# Deployment Guide

## Docker Deployment
1. Build the app:
   ```bash
   docker compose build
   ```
2. Run containers:
   ```bash
   docker compose up
   ```
3. Access the app at `http://localhost:5000`.

## Render / Railway
- Add `DATABASE_URL` environment variable.
- Add `OPENAI_API_KEY` and `SECRET_KEY`.
- Use Docker deployment or build from repository.
- Ensure `requirements.txt` is installed.
- Set `web` service to run `python run.py`.

## PythonAnywhere
1. Upload code and create virtualenv.
2. Install dependencies.
3. Configure `.env` with secrets.
4. Set WSGI entry to `run:app`.
5. Ensure MySQL access by connecting to an external database service.

## Notes
- Use `mysql+pymysql://` connection strings.
- Ensure `FLASK_ENV=production` in environment.
- Do not commit `.env` with secrets.
