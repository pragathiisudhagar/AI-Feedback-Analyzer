# API Documentation

## Authentication

### Register
- Method: `GET`
- URL: `/register`
- Description: Display registration form.

### Register Submit
- Method: `POST`
- URL: `/register`
- Request form fields:
  - `name`
  - `email`
  - `password`
  - `confirm_password`
- Response: Redirect to `/login` on success.

### Login
- Method: `GET`
- URL: `/login`
- Description: Display login form.

### Login Submit
- Method: `POST`
- URL: `/login`
- Request form fields:
  - `email`
  - `password`
- Response: Redirect to `/` or admin dashboard.

### Logout
- Method: `GET`
- URL: `/logout`
- Response: Redirect to login page.

## Customer

### Dashboard
- Method: `GET`
- URL: `/`
- Description: Shows customer feedback history.

### Submit Feedback
- Method: `GET`
- URL: `/feedback/new`
- Description: Render feedback form.

### Submit Feedback Action
- Method: `POST`
- URL: `/feedback/new`
- Request form fields:
  - `category`
  - `rating`
  - `text`
- Response: Redirect to `/`.

## Admin

### Admin Dashboard
- Method: `GET`
- URL: `/admin`
- Description: Shows admin cards and recent feedback.

### Manage Feedback
- Method: `GET`
- URL: `/admin/feedback`
- Query params:
  - `sentiment`
  - `keyword`
- Description: Filter all feedback.

### Feedback Detail
- Method: `GET`
- URL: `/admin/feedback/<feedback_id>`
- Description: Show detailed feedback with AI analysis.

### Generate Report
- Method: `GET`
- URL: `/admin/report`
- Description: Render report generation page.

### Report Submit
- Method: `POST`
- URL: `/admin/report`
- Request form fields:
  - `start_date`
  - `end_date`
- Description: Generate AI summary, issues, and suggestions.

### Download PDF
- Method: `GET`
- URL: `/admin/report/pdf`
- Query params:
  - `start_date`
  - `end_date`
- Description: Download report as PDF.
