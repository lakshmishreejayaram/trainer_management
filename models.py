"""SQLAlchemy ORM models and relationships for the Trainer Management Platform."""

from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from extensions import db, login_manager


def utcnow():
    """Return a timezone-naive UTC datetime for consistent SQLite/SQL compatibility."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(UserMixin, db.Model):
    """Application login user with role-based access control."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="trainer", index=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    last_login_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    trainer_profile = db.relationship(
        "Trainer", back_populates="user", uselist=False, cascade="save-update, merge"
    )
    notifications = db.relationship(
        "Notification",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="Notification.created_at.desc()",
    )
    activity_logs = db.relationship("ActivityLog", back_populates="user", lazy="dynamic")

    def set_password(self, password: str) -> None:
        """Hash and store a plaintext password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        """Verify a plaintext password against the stored hash."""
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def is_manager(self) -> bool:
        return self.role == "manager"

    @property
    def is_trainer(self) -> bool:
        return self.role == "trainer"

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role})>"


@login_manager.user_loader
def load_user(user_id: str):
    """Reload a user object from the user ID stored in the session."""
    return db.session.get(User, int(user_id))


class Trainer(db.Model):
    """Trainer profile and professional metadata."""

    __tablename__ = "trainers"

    id = db.Column(db.Integer, primary_key=True)
    trainer_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), unique=True, nullable=True
    )
    full_name = db.Column(db.String(120), nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(25), nullable=False)
    gender = db.Column(db.String(20), nullable=False)
    profile_picture = db.Column(db.String(255), nullable=True)
    qualification = db.Column(db.String(150), nullable=False)
    specialization = db.Column(db.String(120), nullable=False, index=True)
    technical_skills = db.Column(db.Text, nullable=False)
    years_of_experience = db.Column(db.Integer, nullable=False, default=0)
    joining_date = db.Column(db.Date, nullable=False)
    employment_type = db.Column(db.String(30), nullable=False, default="Full-Time")
    availability_status = db.Column(
        db.String(30), nullable=False, default="Available", index=True
    )
    account_status = db.Column(db.String(20), nullable=False, default="Active", index=True)
    address = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    user = db.relationship("User", back_populates="trainer_profile")
    programs = db.relationship("TrainingProgram", back_populates="lead_trainer")
    batches = db.relationship("Batch", back_populates="assigned_trainer")
    assignments = db.relationship(
        "TrainerAssignment", back_populates="trainer", cascade="all, delete-orphan"
    )
    schedules = db.relationship(
        "TrainingSchedule", back_populates="trainer", cascade="all, delete-orphan"
    )
    attendance_records = db.relationship(
        "Attendance", back_populates="trainer", cascade="all, delete-orphan"
    )
    performance_records = db.relationship(
        "TrainerPerformance", back_populates="trainer", cascade="all, delete-orphan"
    )
    feedback_entries = db.relationship(
        "Feedback", back_populates="trainer", cascade="all, delete-orphan"
    )
    progress_reports = db.relationship(
        "ProgressReport", back_populates="trainer", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Trainer {self.trainer_code} {self.full_name}>"


class TrainingProgram(db.Model):
    """Training curriculum or program offering."""

    __tablename__ = "training_programs"

    id = db.Column(db.Integer, primary_key=True)
    program_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    program_name = db.Column(db.String(150), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    technology_domain = db.Column(db.String(100), nullable=False, index=True)
    duration_weeks = db.Column(db.Integer, nullable=False, default=4)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    assigned_trainer_id = db.Column(
        db.Integer, db.ForeignKey("trainers.id", ondelete="SET NULL"), nullable=True, index=True
    )
    status = db.Column(db.String(30), nullable=False, default="Planned", index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    lead_trainer = db.relationship("Trainer", back_populates="programs")
    batches = db.relationship(
        "Batch", back_populates="program", cascade="all, delete-orphan"
    )
    assignments = db.relationship("TrainerAssignment", back_populates="program")

    def __repr__(self) -> str:
        return f"<TrainingProgram {self.program_code} {self.program_name}>"


class Batch(db.Model):
    """Training cohort / batch belonging to a program."""

    __tablename__ = "batches"

    id = db.Column(db.Integer, primary_key=True)
    batch_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    batch_name = db.Column(db.String(150), nullable=False, index=True)
    program_id = db.Column(
        db.Integer,
        db.ForeignKey("training_programs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    assigned_trainer_id = db.Column(
        db.Integer, db.ForeignKey("trainers.id", ondelete="SET NULL"), nullable=True, index=True
    )
    max_students = db.Column(db.Integer, nullable=False, default=30)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    training_mode = db.Column(db.String(20), nullable=False, default="Online")
    status = db.Column(db.String(30), nullable=False, default="Upcoming", index=True)
    progress_percentage = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    program = db.relationship("TrainingProgram", back_populates="batches")
    assigned_trainer = db.relationship("Trainer", back_populates="batches")
    students = db.relationship("Student", back_populates="batch")
    assignments = db.relationship("TrainerAssignment", back_populates="batch")
    schedules = db.relationship(
        "TrainingSchedule", back_populates="batch", cascade="all, delete-orphan"
    )
    feedback_entries = db.relationship(
        "Feedback", back_populates="batch", cascade="all, delete-orphan"
    )
    progress_reports = db.relationship(
        "ProgressReport", back_populates="batch", cascade="all, delete-orphan"
    )

    @property
    def student_count(self) -> int:
        return len(self.students)

    def __repr__(self) -> str:
        return f"<Batch {self.batch_code} {self.batch_name}>"


class Student(db.Model):
    """Student enrolled in a training batch."""

    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    student_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(25), nullable=False)
    batch_id = db.Column(
        db.Integer, db.ForeignKey("batches.id", ondelete="SET NULL"), nullable=True, index=True
    )
    enrollment_date = db.Column(db.Date, nullable=False)
    course_status = db.Column(db.String(30), nullable=False, default="Enrolled", index=True)
    progress_percentage = db.Column(db.Integer, nullable=False, default=0)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    batch = db.relationship("Batch", back_populates="students")
    feedback_entries = db.relationship("Feedback", back_populates="student")

    def __repr__(self) -> str:
        return f"<Student {self.student_code} {self.full_name}>"


class TrainerAssignment(db.Model):
    """Audit-tracked assignment of a trainer to a program or batch."""

    __tablename__ = "trainer_assignments"

    id = db.Column(db.Integer, primary_key=True)
    trainer_id = db.Column(
        db.Integer, db.ForeignKey("trainers.id", ondelete="CASCADE"), nullable=False, index=True
    )
    program_id = db.Column(
        db.Integer,
        db.ForeignKey("training_programs.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    batch_id = db.Column(
        db.Integer, db.ForeignKey("batches.id", ondelete="CASCADE"), nullable=True, index=True
    )
    assignment_type = db.Column(db.String(20), nullable=False, default="Batch")
    assigned_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=True)
    workload_hours = db.Column(db.Integer, nullable=False, default=10)
    status = db.Column(db.String(20), nullable=False, default="Active", index=True)
    assigned_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    trainer = db.relationship("Trainer", back_populates="assignments")
    program = db.relationship("TrainingProgram", back_populates="assignments")
    batch = db.relationship("Batch", back_populates="assignments")
    assigned_by = db.relationship("User")

    def __repr__(self) -> str:
        return f"<TrainerAssignment trainer={self.trainer_id} type={self.assignment_type}>"


class TrainingSchedule(db.Model):
    """Scheduled training session for a batch and trainer."""

    __tablename__ = "training_schedules"
    __table_args__ = (
        db.Index("ix_schedule_trainer_date", "trainer_id", "training_date"),
        db.Index("ix_schedule_batch_date", "batch_id", "training_date"),
    )

    id = db.Column(db.Integer, primary_key=True)
    session_title = db.Column(db.String(150), nullable=False)
    batch_id = db.Column(
        db.Integer, db.ForeignKey("batches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    trainer_id = db.Column(
        db.Integer, db.ForeignKey("trainers.id", ondelete="CASCADE"), nullable=False, index=True
    )
    training_date = db.Column(db.Date, nullable=False, index=True)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    location_or_link = db.Column(db.String(255), nullable=False)
    session_status = db.Column(db.String(20), nullable=False, default="Scheduled", index=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    batch = db.relationship("Batch", back_populates="schedules")
    trainer = db.relationship("Trainer", back_populates="schedules")
    attendance_records = db.relationship(
        "Attendance", back_populates="schedule", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<TrainingSchedule {self.session_title} on {self.training_date}>"


class Attendance(db.Model):
    """Attendance record for a trainer's scheduled session."""

    __tablename__ = "attendance"
    __table_args__ = (
        db.UniqueConstraint("schedule_id", "trainer_id", name="uq_attendance_schedule_trainer"),
    )

    id = db.Column(db.Integer, primary_key=True)
    schedule_id = db.Column(
        db.Integer,
        db.ForeignKey("training_schedules.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    trainer_id = db.Column(
        db.Integer, db.ForeignKey("trainers.id", ondelete="CASCADE"), nullable=False, index=True
    )
    attendance_date = db.Column(db.Date, nullable=False, index=True)
    check_in_time = db.Column(db.Time, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="Present", index=True)
    remarks = db.Column(db.Text, nullable=True)
    marked_by_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    marked_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    schedule = db.relationship("TrainingSchedule", back_populates="attendance_records")
    trainer = db.relationship("Trainer", back_populates="attendance_records")
    marked_by = db.relationship("User")

    def __repr__(self) -> str:
        return f"<Attendance schedule={self.schedule_id} trainer={self.trainer_id} {self.status}>"


class TrainerPerformance(db.Model):
    """Aggregated performance snapshot for a trainer."""

    __tablename__ = "trainer_performance"
    __table_args__ = (
        db.UniqueConstraint(
            "trainer_id", "evaluation_period", name="uq_trainer_performance_period"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    trainer_id = db.Column(
        db.Integer, db.ForeignKey("trainers.id", ondelete="CASCADE"), nullable=False, index=True
    )
    evaluation_period = db.Column(db.String(50), nullable=False, default="Overall")
    sessions_conducted = db.Column(db.Integer, nullable=False, default=0)
    attendance_percentage = db.Column(db.Float, nullable=False, default=0.0)
    assigned_batches_count = db.Column(db.Integer, nullable=False, default=0)
    completion_rate = db.Column(db.Float, nullable=False, default=0.0)
    average_rating = db.Column(db.Float, nullable=False, default=0.0)
    overall_score = db.Column(db.Float, nullable=False, default=0.0)
    remarks = db.Column(db.Text, nullable=True)
    calculated_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    trainer = db.relationship("Trainer", back_populates="performance_records")

    def __repr__(self) -> str:
        return f"<TrainerPerformance trainer={self.trainer_id} score={self.overall_score}>"


class Feedback(db.Model):
    """Student evaluation and rating for a trainer and batch."""

    __tablename__ = "feedback"

    id = db.Column(db.Integer, primary_key=True)
    trainer_id = db.Column(
        db.Integer, db.ForeignKey("trainers.id", ondelete="CASCADE"), nullable=False, index=True
    )
    batch_id = db.Column(
        db.Integer, db.ForeignKey("batches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    student_id = db.Column(
        db.Integer, db.ForeignKey("students.id", ondelete="SET NULL"), nullable=True, index=True
    )
    reviewer_name = db.Column(db.String(120), nullable=True)
    rating = db.Column(db.Integer, nullable=False)
    comments = db.Column(db.Text, nullable=True)
    submitted_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)

    trainer = db.relationship("Trainer", back_populates="feedback_entries")
    batch = db.relationship("Batch", back_populates="feedback_entries")
    student = db.relationship("Student", back_populates="feedback_entries")

    def __repr__(self) -> str:
        return f"<Feedback trainer={self.trainer_id} rating={self.rating}>"


class Notification(db.Model):
    """User-targeted platform notifications."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(30), nullable=False, default="Announcement", index=True)
    link_url = db.Column(db.String(255), nullable=True)
    is_read = db.Column(db.Boolean, nullable=False, default=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)

    user = db.relationship("User", back_populates="notifications")

    def __repr__(self) -> str:
        return f"<Notification user={self.user_id} {self.title}>"


class ProgressReport(db.Model):
    """Training progress report submitted for a batch."""

    __tablename__ = "progress_reports"

    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(
        db.Integer, db.ForeignKey("batches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    trainer_id = db.Column(
        db.Integer, db.ForeignKey("trainers.id", ondelete="CASCADE"), nullable=False, index=True
    )
    report_date = db.Column(db.Date, nullable=False, index=True)
    topics_covered = db.Column(db.Text, nullable=False)
    completion_percentage = db.Column(db.Integer, nullable=False, default=0)
    challenges = db.Column(db.Text, nullable=True)
    submitted_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    batch = db.relationship("Batch", back_populates="progress_reports")
    trainer = db.relationship("Trainer", back_populates="progress_reports")


class ActivityLog(db.Model):
    """Audit trail powering the dashboard recent activities widget."""

    __tablename__ = "activity_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    action = db.Column(db.String(80), nullable=False)
    entity_type = db.Column(db.String(50), nullable=False)
    entity_id = db.Column(db.Integer, nullable=True)
    description = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)

    user = db.relationship("User", back_populates="activity_logs")
