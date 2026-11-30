# Trainer Management Platform — Project Planning Document

> Generated from [instruction.txt](file:///C:/Users/KSSEM/Desktop/Trainer_platform/instruction.txt)

---

## 1. Project Overview & Objectives

Build a centralized, database-driven **Trainer Management Platform** that enables an organization to manage trainers, training programs, batches, student enrollments, trainer assignments, schedules, attendance, performance metrics, feedback/evaluations, notifications, and operational reports.

### Core Objectives
- Provide a **centralized, dynamic dashboard** where administrators and managers monitor trainer activity, attendance, availability, and upcoming sessions in real time (zero hardcoded statistics).
- Enforce strict **Role-Based Access Control (RBAC)** across three personas: **Admin**, **Manager**, and **Trainer**.
- Deliver full **CRUD workflows**, search/filtering, pagination, conflict detection (for trainer assignments and schedules), progress tracking, and **CSV / Printable / PDF reporting**.
- Keep the architecture clean, modular (Flask Application Factory + Blueprints), secure, and database-portable (SQLite for local development, migration-ready for MySQL/PostgreSQL).

---

## 2. Technology Stack & Constraints

### Approved Stack
| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Core backend logic |
| **Web Framework** | Flask | Routing, Blueprints, Jinja2 SSR, error handling |
| **ORM & Migrations** | Flask-SQLAlchemy (SQLAlchemy 2.x) | Models, relationships, constraints, portable queries |
| **Authentication** | Flask-Login | Session management, user loading, login protection |
| **Forms & Security** | Flask-WTF / WTForms | Server-side validation & global CSRF protection |
| **Frontend Markup & Styling** | HTML5, CSS3, Bootstrap 5, Bootstrap Icons | Responsive layout, modals, tables, forms, custom theme |
| **Client Interactivity** | Vanilla JavaScript + Chart.js | Dashboard charts, calendar/modal helpers, form UX |
| **Reporting / Exports** | Python `csv` stdlib + `fpdf2` (or `reportlab`) | CSV and pure-Python PDF report generation |
| **Database** | SQLite (`instance/trainer_management.db`) | Dev DB; configurable via `DATABASE_URL` for MySQL/PostgreSQL |

### Strict Restrictions (Must Not Use)
- **No** React, Angular, Vue.js, Next.js, or any SPA/frontend JS framework.
- **No** Tailwind CSS.
- **No** Node.js or `npm` (Bootstrap 5, Bootstrap Icons, and Chart.js are loaded via CDN or vendored static files under `static/vendor/`).
- **No** placeholder functions, mocked metrics, or static UI-only prototypes.

---

## 3. User Roles & Permission Matrix (RBAC)

Authentication is handled via Flask-Login (`User` model). Every protected route uses `@login_required` plus a custom `@role_required(...)` decorator, and Trainer-scoped routes enforce **object-level ownership** (a Trainer can only access their own profile, assigned programs/batches/students, schedules, and metrics).

| Capability / Module | Admin | Manager | Trainer |
| :--- | :---: | :---: | :---: |
| **Dashboard** | Full org metrics & charts | Org monitoring metrics & charts | Personal summary & upcoming schedule |
| **User Accounts Management** | Create, edit, activate/deactivate, reset passwords | No access | No access |
| **Trainers (CRUD)** | Full CRUD + activate/deactivate | View list & details | View/edit limited personal profile fields |
| **Training Programs** | Full CRUD + assign trainers | View programs & progress | View assigned programs |
| **Batches** | Full CRUD + assign trainers | View batches & track progress | View assigned batches & submit progress reports |
| **Trainer Assignments** | Assign, reassign, conflict checks | View assignments & workload | View personal assignments |
| **Schedule Management** | Create, edit, cancel, conflict checks | View daily/weekly/monthly schedules | View own daily/weekly/monthly schedules |
| **Attendance Management** | View, mark, edit, export | View & track attendance, export | Mark/submit attendance for assigned sessions, view own history |
| **Student Management** | Full CRUD + assign to batches | View students & progress | View students in assigned batches & update progress |
| **Trainer Performance** | View & recalculate all trainers | View all trainer performance reports | View personal performance metrics |
| **Feedback & Evaluation** | Collect, view all, generate reports | View feedback & evaluation reports | View feedback on own sessions |
| **Reports & Analytics** | All reports + CSV/Print/PDF | Operational reports + CSV/Print/PDF | Personal schedule/attendance summary |
| **Notifications** | View & post announcements | View & post operational alerts | View personal notifications & mark read |

---

## 4. Database Design (SQLAlchemy ORM)

### Design Principles
- **Portability**: Use standard SQLAlchemy column types (`Integer`, `String`, `Text`, `Boolean`, `Date`, `Time`, `DateTime`, `Numeric`/`Float`, `Enum` stored as constrained strings) and read `SQLALCHEMY_DATABASE_URI` from environment config so switching from `sqlite:///...` to `mysql+pymysql://...` or `postgresql+psycopg2://...` requires only a connection string and driver change.
- **Surrogate & Business IDs**: Every entity uses an integer `id` primary key for fast foreign-key joins, plus an auto-generated unique business code (e.g., `TRN-0001`, `PRG-0001`, `BAT-0001`, `STU-0001`) where specified.
- **Integrity**: Explicit `ForeignKey` constraints, `unique=True` constraints, `nullable=False` on required fields, and `index=True` on search, filter, and date/status columns.

### Entity-Relationship Diagram

```mermaid
erDiagram
    users ||--o| trainers : "links to profile"
    users ||--o{ notifications : "receives"
    trainers ||--o{ training_programs : "lead trainer"
    training_programs ||--o{ batches : "contains"
    trainers ||--o{ batches : "primary trainer"
    batches ||--o{ students : "enrolls"
    trainers ||--o{ trainer_assignments : "assigned via"
    training_programs ||--o{ trainer_assignments : "program assignment"
    batches ||--o{ trainer_assignments : "batch assignment"
    trainers ||--o{ training_schedules : "conducts"
    batches ||--o{ training_schedules : "scheduled for"
    training_schedules ||--o{ attendance : "session attendance"
    trainers ||--o{ attendance : "trainer attendance"
    trainers ||--o{ trainer_performance : "evaluated in"
    trainers ||--o{ feedback : "receives"
    batches ||--o{ feedback : "batch context"
    students ||--o{ feedback : "submits"
    batches ||--o{ progress_reports : "tracks progress"
    trainers ||--o{ progress_reports : "submits"
```

### Table Specifications

1. **`users`**
   - `id` (PK, Integer)
   - `username` (String(80), Unique, Not Null, Index)
   - `email` (String(120), Unique, Not Null, Index)
   - `password_hash` (String(255), Not Null)
   - `full_name` (String(120), Not Null)
   - `role` (String(20), Not Null, Index — `'admin' | 'trainer' | 'manager'`)
   - `is_active` (Boolean, Default `True`, Not Null)
   - `last_login_at` (DateTime, Nullable)
   - `created_at`, `updated_at` (DateTime)

2. **`trainers`**
   - `id` (PK, Integer)
   - `trainer_code` (String(20), Unique, Not Null, Index — auto-generated e.g. `TRN-0001`)
   - `user_id` (FK -> `users.id`, Unique, Nullable — links login account)
   - `full_name` (String(120), Not Null, Index)
   - `email` (String(120), Unique, Not Null, Index)
   - `phone` (String(25), Not Null)
   - `gender` (String(20), Not Null — `'Male' | 'Female' | 'Other'`)
   - `profile_picture` (String(255), Nullable — relative path under `static/uploads/profiles/`)
   - `qualification` (String(150), Not Null)
   - `specialization` (String(120), Not Null, Index)
   - `technical_skills` (Text, Not Null — comma-separated or structured list)
   - `years_of_experience` (Integer, Not Null, Default `0`)
   - `joining_date` (Date, Not Null)
   - `employment_type` (String(30), Not Null — `'Full-Time' | 'Part-Time' | 'Contract' | 'Freelance'`)
   - `availability_status` (String(30), Not Null, Index — `'Available' | 'Busy' | 'On Leave' | 'Unavailable'`)
   - `account_status` (String(20), Not Null, Index — `'Active' | 'Inactive'`)
   - `address` (Text, Nullable)
   - `created_at`, `updated_at` (DateTime)

3. **`training_programs`**
   - `id` (PK, Integer)
   - `program_code` (String(20), Unique, Not Null, Index — e.g. `PRG-0001`)
   - `program_name` (String(150), Unique, Not Null, Index)
   - `description` (Text, Not Null)
   - `technology_domain` (String(100), Not Null, Index)
   - `duration_weeks` (Integer, Not Null — or duration value + unit)
   - `start_date` (Date, Not Null)
   - `end_date` (Date, Not Null)
   - `assigned_trainer_id` (FK -> `trainers.id`, Nullable, Index)
   - `status` (String(30), Not Null, Index — `'Planned' | 'Active' | 'Completed' | 'On Hold' | 'Cancelled'`)
   - `created_at`, `updated_at` (DateTime)

4. **`batches`**
   - `id` (PK, Integer)
   - `batch_code` (String(20), Unique, Not Null, Index — e.g. `BAT-0001`)
   - `batch_name` (String(150), Not Null, Index)
   - `program_id` (FK -> `training_programs.id`, Not Null, Index)
   - `assigned_trainer_id` (FK -> `trainers.id`, Nullable, Index)
   - `max_students` (Integer, Not Null, Default `30`) *(Note: active student count is dynamically computed from `students` relationship; `max_students` sets capacity)*
   - `start_date` (Date, Not Null)
   - `end_date` (Date, Not Null)
   - `training_mode` (String(20), Not Null — `'Online' | 'Offline' | 'Hybrid'`)
   - `status` (String(30), Not Null, Index — `'Upcoming' | 'Ongoing' | 'Completed' | 'Cancelled'`)
   - `progress_percentage` (Integer, Not Null, Default `0`)
   - `created_at`, `updated_at` (DateTime)

5. **`students`**
   - `id` (PK, Integer)
   - `student_code` (String(20), Unique, Not Null, Index — e.g. `STU-0001`)
   - `full_name` (String(120), Not Null, Index)
   - `email` (String(120), Unique, Not Null, Index)
   - `phone` (String(25), Not Null)
   - `batch_id` (FK -> `batches.id`, Nullable, Index)
   - `enrollment_date` (Date, Not Null)
   - `course_status` (String(30), Not Null, Index — `'Enrolled' | 'In Progress' | 'Completed' | 'Dropped'`)
   - `progress_percentage` (Integer, Not Null, Default `0`)
   - `notes` (Text, Nullable)
   - `created_at`, `updated_at` (DateTime)

6. **`trainer_assignments`**
   - `id` (PK, Integer)
   - `trainer_id` (FK -> `trainers.id`, Not Null, Index)
   - `program_id` (FK -> `training_programs.id`, Nullable, Index)
   - `batch_id` (FK -> `batches.id`, Nullable, Index)
   - `assignment_type` (String(20), Not Null — `'Program' | 'Batch'`)
   - `assigned_date` (Date, Not Null)
   - `end_date` (Date, Nullable)
   - `workload_hours` (Integer, Not Null, Default `0`)
   - `status` (String(20), Not Null, Index — `'Active' | 'Completed' | 'Reassigned' | 'Cancelled'`)
   - `assigned_by_id` (FK -> `users.id`, Not Null)
   - `notes` (Text, Nullable)
   - `created_at` (DateTime)

7. **`training_schedules`**
   - `id` (PK, Integer)
   - `session_title` (String(150), Not Null)
   - `batch_id` (FK -> `batches.id`, Not Null, Index)
   - `trainer_id` (FK -> `trainers.id`, Not Null, Index)
   - `training_date` (Date, Not Null, Index)
   - `start_time` (Time, Not Null)
   - `end_time` (Time, Not Null)
   - `location_or_link` (String(255), Not Null)
   - `session_status` (String(20), Not Null, Index — `'Scheduled' | 'Completed' | 'Cancelled' | 'Rescheduled'`)
   - `notes` (Text, Nullable)
   - `created_at`, `updated_at` (DateTime)
   - *Composite Index*: `(trainer_id, training_date)` and `(batch_id, training_date)` for fast conflict detection and calendar queries.

8. **`attendance`**
   - `id` (PK, Integer)
   - `schedule_id` (FK -> `training_schedules.id`, Not Null, Index)
   - `trainer_id` (FK -> `trainers.id`, Not Null, Index)
   - `attendance_date` (Date, Not Null, Index)
   - `check_in_time` (Time, Nullable)
   - `status` (String(20), Not Null, Index — `'Present' | 'Absent' | 'Late' | 'Leave'`)
   - `remarks` (Text, Nullable)
   - `marked_by_id` (FK -> `users.id`, Not Null)
   - `marked_at` (DateTime, Not Null)
   - *Unique Constraint*: `(schedule_id, trainer_id)` so duplicate attendance rows for the same session/trainer are prevented.

9. **`trainer_performance`**
   - `id` (PK, Integer)
   - `trainer_id` (FK -> `trainers.id`, Not Null, Index)
   - `evaluation_period` (String(50), Not Null — e.g., `'2026-11'` or `'Q4-2026'` or `'Overall'`)
   - `sessions_conducted` (Integer, Not Null, Default `0`)
   - `attendance_percentage` (Float, Not Null, Default `0.0`)
   - `assigned_batches_count` (Integer, Not Null, Default `0`)
   - `completion_rate` (Float, Not Null, Default `0.0`)
   - `average_rating` (Float, Not Null, Default `0.0`)
   - `overall_score` (Float, Not Null, Default `0.0`)
   - `remarks` (Text, Nullable)
   - `calculated_at` (DateTime, Not Null)
   - *Unique Constraint*: `(trainer_id, evaluation_period)`.

10. **`feedback`**
    - `id` (PK, Integer)
    - `trainer_id` (FK -> `trainers.id`, Not Null, Index)
    - `batch_id` (FK -> `batches.id`, Not Null, Index)
    - `student_id` (FK -> `students.id`, Nullable, Index)
    - `reviewer_name` (String(120), Nullable — fallback if anonymous/external)
    - `rating` (Integer, Not Null — validated `1` to `5`)
    - `comments` (Text, Nullable)
    - `submitted_at` (DateTime, Not Null, Index)

11. **`notifications`**
    - `id` (PK, Integer)
    - `user_id` (FK -> `users.id`, Not Null, Index)
    - `title` (String(150), Not Null)
    - `message` (Text, Not Null)
    - `category` (String(30), Not Null, Index — `'Assignment' | 'Session' | 'Schedule' | 'Attendance' | 'Completion' | 'Announcement'`)
    - `link_url` (String(255), Nullable)
    - `is_read` (Boolean, Default `False`, Not Null, Index)
    - `created_at` (DateTime, Not Null, Index)

12. **Supporting Tables (for full functional coverage)**
    - **`progress_reports`** (supports Trainer role requirement *"Submit training progress reports"* & Batch progress tracking): `id`, `batch_id` (FK), `trainer_id` (FK), `report_date`, `topics_covered`, `completion_percentage`, `challenges`, `submitted_at`.
    - **`activity_logs`** (supports Dashboard *"Recent activities"*): `id`, `user_id` (FK), `action`, `entity_type`, `entity_id`, `description`, `created_at`.

---

## 5. Project Directory Structure

Using Flask Blueprints and Application Factory pattern, aligned with Section 8 of `instruction.txt`:

```text
trainer_management/
├── app.py                      # Application factory (create_app) & CLI commands
├── config.py                   # Dev / Test / Prod configs (SQLite -> MySQL/PostgreSQL via env)
├── extensions.py               # db, login_manager, csrf instances
├── models.py                   # All SQLAlchemy models & relationships
├── forms.py                    # Shared/modular WTForms (or forms/ package)
├── decorators.py               # @role_required, trainer ownership helpers
├── seed.py                     # Database initialization & realistic sample data
├── requirements.txt            # Pinned Python dependencies
├── README.md                   # Setup, credentials, architecture & run guide
├── utils/
│   ├── __init__.py
│   ├── code_generator.py       # Auto-ID generator (TRN-0001, PRG-0001, etc.)
│   ├── file_upload.py          # Secure profile image upload & deletion
│   ├── notifications.py        # Helper to emit notifications & activity logs
│   ├── conflicts.py            # Assignment & schedule overlap detection
│   ├── metrics.py              # Dynamic performance score & attendance calculators
│   └── exports.py              # CSV & PDF report builders
├── routes/
│   ├── __init__.py             # Blueprint registration
│   ├── auth.py                 # Login, logout, change password, user management (Admin)
│   ├── dashboard.py            # Role-aware dynamic dashboard & chart JSON endpoints
│   ├── trainers.py             # Trainer CRUD, search, filter, deactivate, profile view
│   ├── programs.py             # Training Program CRUD & trainer linking
│   ├── batches.py              # Batch CRUD, progress updates, progress reports
│   ├── assignments.py          # Trainer assignments, reassignments, workload, conflicts
│   ├── schedules.py            # Calendar & list views (daily/weekly/monthly), conflict checks
│   ├── attendance.py           # Mark attendance, history, percentages, reports
│   ├── students.py             # Student CRUD, batch enrollment, progress tracking
│   ├── performance.py          # Performance calculation, monitoring, reports
│   ├── feedback.py             # Student feedback submission, history, avg ratings
│   ├── reports.py              # Unified Reports & Analytics + CSV/Print/PDF export
│   └── notifications.py        # Notification center, mark read, admin announcements
├── templates/
│   ├── base.html               # Master layout (CSS, Bootstrap 5, JS, modals)
│   ├── sidebar.html            # Dark navy role-aware responsive sidebar
│   ├── navbar.html             # Top bar (user menu, unread notification bell + badge)
│   ├── dashboard.html          # Summary cards, charts, upcoming schedules, recent activity
│   ├── login.html              # Styled login page
│   ├── errors/                 # 403.html, 404.html, 500.html
│   ├── partials/               # _pagination.html, _empty_state.html, _flash.html
│   ├── auth/                   # users_list.html, user_form.html, profile.html
│   ├── trainers/               # list.html, form.html, detail.html
│   ├── programs/               # list.html, form.html, detail.html
│   ├── batches/                # list.html, form.html, detail.html, progress_form.html
│   ├── assignments/            # list.html, form.html, workload.html
│   ├── schedules/              # list.html, calendar.html, form.html
│   ├── attendance/             # list.html, mark.html, trainer_history.html
│   ├── students/               # list.html, form.html, detail.html
│   ├── performance/            # list.html, detail.html
│   ├── feedback/               # list.html, form.html, trainer_feedback.html
│   ├── reports/                # index.html, preview.html, print_report.html
│   └── notifications/          # list.html, announce.html
├── static/
│   ├── css/
│   │   └── style.css           # Custom Navy/Light-Blue/Teal theme & print styles
│   ├── js/
│   │   └── script.js           # Sidebar toggle, charts, delete modals, client UX
│   ├── images/                 # Default avatar, branding logo
│   └── uploads/
│       └── profiles/           # Uploaded trainer profile photos
├── tests/                      # Automated pytest / unittest suite
│   ├── test_auth.py
│   ├── test_trainers_programs_batches.py
│   ├── test_conflicts_attendance.py
│   └── test_performance_reports.py
└── instance/
    └── trainer_management.db   # SQLite database (auto-created)
```

---

## 6. Module-by-Module Functional Plan

### Module 1: Dashboard (`routes/dashboard.py`)
- **Dynamic KPI Cards** (queried live from SQLAlchemy):
  - Total Trainers, Active Trainers, Inactive Trainers
  - Total Training Programs, Total Batches
  - Upcoming Training Sessions (next 7 days / scheduled)
  - Today's Attendance Summary (Present / Late / Absent / Leave)
  - Trainer Availability Breakdown (Available / Busy / On Leave)
- **Visualizations (Chart.js via Vanilla JS)**:
  - Trainer Availability Doughnut Chart
  - Weekly/Monthly Attendance Trend Bar/Line Chart
  - Batch Status Distribution Chart
- **Panels**: Upcoming Schedules table + Recent Activities feed.
- **Role Adaptation**: Trainers see their own assigned batches, upcoming sessions, personal attendance rate, and average rating.

### Module 2: Trainer Management (`routes/trainers.py`)
- Complete CRUD with auto-generated `TRN-XXXX` IDs.
- Profile picture upload with MIME/extension validation (`jpg`, `jpeg`, `png`, `webp`), max 2 MB, UUID filename, fallback default avatar.
- Search by name, email, skills, or Trainer ID; filter by `specialization`, `availability_status`, `account_status`, and `employment_type`.
- Server-side pagination (`paginate(page=..., per_page=10)`).
- Soft deactivation (`account_status = 'Inactive'`, disabling linked `User` login) and safe delete (with confirmation modal & dependency check).

### Module 3: Training Program Management (`routes/programs.py`)
- Create, edit, view details, delete/archive programs (`PRG-XXXX`).
- Validate `end_date >= start_date`.
- Assign lead trainer to a program; filter by `technology_domain` and `status`.

### Module 4: Batch Management (`routes/batches.py`)
- Create, edit, view details (`BAT-XXXX`), link to `TrainingProgram` and `Trainer`.
- Dynamically display enrolled student count (`len(batch.students)`) vs capacity (`max_students`).
- Track batch progress (`progress_percentage` 0–100) and view/submit **Training Progress Reports** (accessible by Admin & assigned Trainer).

### Module 5: Trainer Assignment (`routes/assignments.py`)
- Dedicated assignment workflow to assign or reassign trainers to Programs or Batches.
- **Conflict Prevention**:
  - Block assigning an `Inactive` or `Unavailable` trainer.
  - Check overlapping batch/program date ranges and workload threshold (configurable max concurrent active batches/hours) and warn or block conflicting assignments.
- **Workload View**: Table/progress bars showing active programs, active batches, scheduled weekly hours, and availability status per trainer.
- Trigger `Notification` on new assignment or reassignment.

### Module 6: Schedule Management (`routes/schedules.py`)
- Create, edit, reschedule, and cancel training sessions (`training_schedules`).
- Support Online (meeting URL) and Offline (room/location) sessions.
- **Conflict Detection**: Before saving, query non-cancelled sessions on the same `training_date` where `existing.start_time < new.end_time AND existing.end_time > new.start_time` for the same `trainer_id` or same `batch_id`. Reject with clear validation feedback.
- **Views**: Daily, Weekly, and Monthly schedule views (clean Bootstrap table/grid calendar built with Jinja2 + Vanilla JS view switcher, no external heavy framework required).
- Trigger `Notification` on schedule creation, update, or cancellation.

### Module 7: Attendance Management (`routes/attendance.py`)
- Mark attendance per scheduled session with status (`Present`, `Absent`, `Late`, `Leave`), date, check-in time, and remarks.
- Trainers can mark/submit attendance for their own assigned sessions; Admins can mark/edit any session.
- **Dynamic Attendance Percentage**: `(Present + Late) / Total Marked Sessions * 100` (with breakdown by status).
- Filter attendance history by trainer, batch, date range, and status.

### Module 8: Student Management (`routes/students.py`)
- Student CRUD (`STU-XXXX`), assign/transfer student to a batch (checking batch `max_students` capacity), update `course_status` and `progress_percentage`.
- Search by name/email/student ID and filter by batch and course status.
- Trainers can view students enrolled in their assigned batches.

### Module 9: Trainer Performance Management (`routes/performance.py`)
- Dynamically calculate & persist/refresh `trainer_performance` metrics:
  1. `sessions_conducted` (count of `Completed` schedules)
  2. `attendance_percentage` (from `attendance`)
  3. `assigned_batches_count` (active/completed batches)
  4. `completion_rate` (completed batches / total assigned batches, or avg batch progress)
  5. `average_rating` (average from `feedback`)
  6. `overall_score` — weighted composite formula (e.g., `0.30 * attendance_pct + 0.30 * completion_rate + 0.40 * (average_rating * 20)` scaled to 0–100).
- Accessible to Admin and Manager for all trainers; Trainer sees personal performance breakdown.

### Module 10: Feedback & Evaluation (`routes/feedback.py`)
- Submit student feedback (selecting batch, trainer, student, 1–5 star rating, comments).
- View trainer feedback history, rating distribution (5★ to 1★), and computed average rating.
- Automatically refresh trainer's cached/latest performance rating on submission.

### Module 11: Reports & Analytics (`routes/reports.py`)
- Unified report center supporting all 8 required report types:
  1. Trainer Details
  2. Trainer Availability
  3. Trainer Assignments
  4. Training Schedules
  5. Attendance
  6. Batch Progress
  7. Trainer Performance
  8. Student Feedback
- Filters: Date range (`start_date`, `end_date`), trainer, program, batch, status, search keyword.
- Outputs:
  - Interactive HTML preview table
  - **Print-friendly view** (`@media print` CSS hiding sidebar/navbar/buttons)
  - **CSV Export** (`Response` with `text/csv` attachment)
  - **PDF Export** (using pure-Python `fpdf2` so it works cleanly on Windows without external C/GTK binaries)

### Module 12: Notifications (`routes/notifications.py`)
- Event-driven in-app notifications triggered automatically for:
  - New trainer assignments / reassignments
  - Upcoming training sessions (surfaced on dashboard & reminder check)
  - Schedule changes / cancellations
  - Attendance updates
  - Batch / training completion
  - Admin-broadcast announcements (to all users or by role)
- Navbar bell dropdown showing unread count + latest notifications; dedicated Notifications page with "Mark as read" and "Mark all as read".

---

## 7. UI/UX & Theme Architecture

### Color Palette (`static/css/style.css`)
- **Primary**: Navy Blue (`#0F2C59`)
- **Secondary**: Light Blue (`#DBEAFE` / `#60A5FA`)
- **Background**: Light Grey (`#F4F6F9`)
- **Cards**: White (`#FFFFFF`) with subtle border & shadow
- **Sidebar**: Dark Navy (`#0A192F`) with active teal indicator
- **Accent**: Teal (`#0D9488`)

### Reusable Jinja2 Templates
- `base.html`: Responsive wrapper, flash toast/alert region, Bootstrap 5 bundle, global delete confirmation modal, Chart.js inclusion block.
- `sidebar.html`: Collapsible responsive sidebar (offcanvas on mobile, fixed on desktop) showing links filtered by `current_user.role`.
- `navbar.html`: Page title/breadcrumbs, quick search or date badge, notification bell with unread counter, user profile dropdown & logout.
- `partials/_pagination.html`, `partials/_empty_state.html`, `partials/_flash.html`: Consistent UX across all modules, including empty-state illustrations/messages when queries return zero rows.

---

## 8. Security & Validation Checklist

- **Password Hashing**: `werkzeug.security.generate_password_hash` / `check_password_hash`.
- **CSRF Protection**: `CSRFProtect(app)` on all POST/PUT/DELETE forms and AJAX actions.
- **Session Hardening**: `SESSION_COOKIE_HTTPONLY = True`, `SESSION_COOKIE_SAMESITE = 'Lax'`, `login_manager.session_protection = 'strong'`.
- **Input & Server Validation**: WTForms validators (`DataRequired`, `Email`, `Length`, `NumberRange`, `Optional`, custom date/time range validators) on every form.
- **SQL Injection Protection**: 100% SQLAlchemy ORM queries; zero raw string-interpolated SQL.
- **Secure Uploads**: Whitelist extensions (`png`, `jpg`, `jpeg`, `webp`), `werkzeug.utils.secure_filename`, UUID prefix, 2 MB `MAX_CONTENT_LENGTH`.
- **Error Handling**: Custom `403.html`, `404.html`, `500.html` pages with DB session rollback on 500 errors.

---

## 9. Step-by-Step 12-Phase Development Roadmap

Aligned directly with Section 10 of `instruction.txt`:

| Phase | Scope | Key Deliverables | Verification Gate |
| :--- | :--- | :--- | :--- |
| **Phase 1** | Project setup & Flask configuration | Folder layout, `requirements.txt`, `config.py`, `extensions.py`, `app.py` | App boots cleanly; `/` responds without import/config errors |
| **Phase 2** | Database models & relationships | `models.py` (all 11 core + supporting tables), `utils/code_generator.py`, `seed.py` | `init_db` creates `trainer_management.db`; sample records insert & query cleanly |
| **Phase 3** | Authentication & RBAC | `routes/auth.py`, `decorators.py`, `login.html`, Admin user management | Login/logout works; unauthorized roles get `403`; CSRF active on forms |
| **Phase 4** | Dashboard & common UI | `base.html`, `sidebar.html`, `navbar.html`, `style.css`, `script.js`, `routes/dashboard.py`, `dashboard.html` | Dynamic KPI cards, Chart.js charts, recent activities, mobile sidebar work |
| **Phase 5** | Trainer management | `routes/trainers.py`, `utils/file_upload.py`, `templates/trainers/*` | CRUD, photo upload, search, filters, pagination, soft deactivation pass |
| **Phase 6** | Program & Batch management | `routes/programs.py`, `routes/batches.py`, `templates/programs/*`, `templates/batches/*` | CRUD, date validation, progress tracking, progress reports pass |
| **Phase 7** | Trainer assignment | `routes/assignments.py`, `utils/conflicts.py`, `templates/assignments/*` | Assign/reassign works; conflicting/inactive assignments blocked; workload accurate |
| **Phase 8** | Schedule management | `routes/schedules.py`, `templates/schedules/*` | Daily/weekly/monthly views render; time-overlap conflict check blocks collisions |
| **Phase 9** | Attendance & Student management | `routes/attendance.py`, `routes/students.py`, `templates/attendance/*`, `templates/students/*` | Attendance marking, percentage calc, student enrollment & capacity check pass |
| **Phase 10** | Performance & Feedback | `routes/performance.py`, `routes/feedback.py`, `utils/metrics.py`, templates | Feedback ratings update averages; overall performance scores calculate accurately |
| **Phase 11** | Reports & Notifications | `routes/reports.py`, `routes/notifications.py`, `utils/exports.py`, templates | All 8 reports filter cleanly; CSV, Print, and PDF downloads work; notifications fire |
| **Phase 12** | Testing, validation & documentation | `tests/*`, E2E functional audit, `README.md` | All automated tests & Section 9 manual checks pass; clean fresh-install test |

---

## 10. Seeding, Execution & Final Deliverables

### Local Development Setup Flow (Target)
1. Create Python virtual environment (`python -m venv venv`) and activate it.
2. Install dependencies (`pip install -r requirements.txt`).
3. Initialize & seed database (`python seed.py` or `flask init-db && flask seed-db`).
4. Run Flask development server (`python app.py` or `flask run`).
5. Log in using seeded development credentials (Admin, Manager, and Trainer accounts documented in `README.md`).

### Final Deliverables Checklist
- [ ] Complete Flask source code (`app.py`, `config.py`, `models.py`, `routes/`, `utils/`, `decorators.py`)
- [ ] All Jinja2 HTML templates (`base.html`, `sidebar.html`, `navbar.html`, `dashboard.html`, module templates, error pages)
- [ ] Custom CSS (`static/css/style.css`) and Vanilla JS (`static/js/script.js`)
- [ ] Database initialization & sample data seeding script (`seed.py`)
- [ ] `requirements.txt` and comprehensive `README.md` (installation, execution, default dev login credentials)
- [ ] Automated test suite verifying auth, RBAC, CRUD, conflict detection, attendance/performance math, and exports
