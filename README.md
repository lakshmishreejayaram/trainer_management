# Trainer Management Platform

A centralized, database-driven **Trainer Management Platform** built with **Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, Jinja2, Bootstrap 5, and Vanilla JavaScript**.

## Features
- **Role-Based Authentication & Access Control**: Admin, Manager, and Trainer roles with session protection, password hashing, and CSRF defense.
- **Dynamic Operations Dashboard**: Real-time database KPIs, Chart.js visualizations (Trainer Availability, 30-Day Attendance, Batch Status), upcoming schedules, top performers, and recent activities.
- **12 Integrated Modules**:
  1. Dashboard
  2. Trainer Management (CRUD, photo upload, search, filters, pagination, soft activation/deactivation)
  3. Training Program Management
  4. Batch Management & Training Progress Reports
  5. Trainer Assignment & Workload Tracker (with conflict & overload checks)
  6. Schedule Management (Daily / Weekly / Monthly views + time-overlap conflict detection)
  7. Attendance Management (Present/Absent/Late/Leave, percentage calculation, history)
  8. Student Management (CRUD, batch enrollment with capacity checks)
  9. Trainer Performance Monitoring & Composite Scoring
  10. Feedback & Evaluation (1-5 star ratings, history, rating distribution)
  11. Reports & Analytics (8 report types, date/keyword filters, Print, CSV & PDF exports)
  12. In-App Notifications & Announcements

## Installation & Setup

1. **Create and activate a virtual environment** (recommended):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Install Python dependencies**:
   ```powershell
   python -m pip install -r requirements.txt
   ```

3. **Initialize & seed the SQLite database**:
   ```powershell
   python seed.py
   ```
   *(The application also auto-creates and seeds `instance/trainer_management.db` on first startup if empty.)*

4. **Run the application**:
   ```powershell
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

## Default Development Login Credentials

| Role | Username | Email | Password |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `admin@trainerhub.com` | `Admin@123` |
| **Manager** | `manager` | `manager@trainerhub.com` | `Manager@123` |
| **Trainer** | `trainer1` | `rohan.verma@trainerhub.com` | `Trainer@123` |

## Database Migration (MySQL / PostgreSQL)
Set the `DATABASE_URL` environment variable before starting the app (and install the corresponding DB driver such as `pymysql` or `psycopg2-binary`):
- MySQL: `mysql+pymysql://user:password@host:3306/trainer_management`
- PostgreSQL: `postgresql+psycopg2://user:password@host:5432/trainer_management`

## Running Automated Tests
```powershell
python -m pytest -v
```
