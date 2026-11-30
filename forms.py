"""WTForms classes with server-side validation for all platform modules."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import (
    BooleanField,
    DateField,
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    TextAreaField,
    TimeField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    InputRequired,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)


class LoginForm(FlaskForm):
    """User login form."""

    username = StringField("Username or Email", validators=[DataRequired(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired()])
    remember_me = BooleanField("Remember Me")


class UserAccountForm(FlaskForm):
    """Admin user account creation and editing form."""

    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    full_name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    role = SelectField(
        "Role",
        choices=[("admin", "Admin"), ("manager", "Manager"), ("trainer", "Trainer")],
        validators=[DataRequired()],
    )
    is_active = BooleanField("Active Account", default=True)
    password = PasswordField("Password", validators=[Optional(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[Optional(), EqualTo("password", message="Passwords must match.")],
    )


class ChangePasswordForm(FlaskForm):
    """Self-service password update form."""

    current_password = PasswordField("Current Password", validators=[DataRequired()])
    new_password = PasswordField("New Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm New Password",
        validators=[DataRequired(), EqualTo("new_password", message="Passwords must match.")],
    )


class TrainerForm(FlaskForm):
    """Create / Edit trainer profile form."""

    full_name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email Address", validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField("Phone Number", validators=[DataRequired(), Length(min=7, max=25)])
    gender = SelectField(
        "Gender",
        choices=[("Male", "Male"), ("Female", "Female"), ("Other", "Other")],
        validators=[DataRequired()],
    )
    profile_picture = FileField(
        "Profile Picture",
        validators=[
            Optional(),
            FileAllowed(["jpg", "jpeg", "png", "webp"], "Images only (JPG, PNG, WEBP)."),
        ],
    )
    qualification = StringField("Qualification", validators=[DataRequired(), Length(max=150)])
    specialization = StringField("Specialization", validators=[DataRequired(), Length(max=120)])
    technical_skills = TextAreaField(
        "Technical Skills (comma-separated)", validators=[DataRequired()]
    )
    years_of_experience = IntegerField(
        "Years of Experience", validators=[InputRequired(), NumberRange(min=0, max=60)]
    )
    joining_date = DateField("Joining Date", validators=[DataRequired()])
    employment_type = SelectField(
        "Employment Type",
        choices=[
            ("Full-Time", "Full-Time"),
            ("Part-Time", "Part-Time"),
            ("Contract", "Contract"),
            ("Freelance", "Freelance"),
        ],
        validators=[DataRequired()],
    )
    availability_status = SelectField(
        "Availability Status",
        choices=[
            ("Available", "Available"),
            ("Busy", "Busy"),
            ("On Leave", "On Leave"),
            ("Unavailable", "Unavailable"),
        ],
        validators=[DataRequired()],
    )
    account_status = SelectField(
        "Account Status",
        choices=[("Active", "Active"), ("Inactive", "Inactive")],
        validators=[DataRequired()],
    )
    address = TextAreaField("Address", validators=[Optional(), Length(max=500)])
    create_login_account = BooleanField("Create / Link Trainer Login Account")
    login_username = StringField("Login Username", validators=[Optional(), Length(min=3, max=80)])
    login_password = PasswordField("Initial Password", validators=[Optional(), Length(min=6, max=128)])


class TrainerSelfProfileForm(FlaskForm):
    """Limited profile fields editable by a logged-in trainer."""

    phone = StringField("Phone Number", validators=[DataRequired(), Length(min=7, max=25)])
    technical_skills = TextAreaField("Technical Skills", validators=[DataRequired()])
    availability_status = SelectField(
        "Availability Status",
        choices=[
            ("Available", "Available"),
            ("Busy", "Busy"),
            ("On Leave", "On Leave"),
            ("Unavailable", "Unavailable"),
        ],
        validators=[DataRequired()],
    )
    address = TextAreaField("Address", validators=[Optional(), Length(max=500)])
    profile_picture = FileField(
        "Profile Picture",
        validators=[
            Optional(),
            FileAllowed(["jpg", "jpeg", "png", "webp"], "Images only (JPG, PNG, WEBP)."),
        ],
    )


class TrainingProgramForm(FlaskForm):
    """Training Program CRUD form."""

    program_name = StringField("Program Name", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Description", validators=[DataRequired()])
    technology_domain = StringField(
        "Technology / Domain", validators=[DataRequired(), Length(max=100)]
    )
    duration_weeks = IntegerField(
        "Duration (Weeks)", validators=[DataRequired(), NumberRange(min=1, max=104)]
    )
    start_date = DateField("Start Date", validators=[DataRequired()])
    end_date = DateField("End Date", validators=[DataRequired()])
    assigned_trainer_id = SelectField("Lead Trainer", coerce=int, validators=[Optional()])
    status = SelectField(
        "Program Status",
        choices=[
            ("Planned", "Planned"),
            ("Active", "Active"),
            ("Completed", "Completed"),
            ("On Hold", "On Hold"),
            ("Cancelled", "Cancelled"),
        ],
        validators=[DataRequired()],
    )

    def validate_end_date(self, field):
        if self.start_date.data and field.data and field.data < self.start_date.data:
            raise ValidationError("End date cannot be earlier than start date.")


class BatchForm(FlaskForm):
    """Batch CRUD form."""

    batch_name = StringField("Batch Name", validators=[DataRequired(), Length(max=150)])
    program_id = SelectField("Training Program", coerce=int, validators=[DataRequired()])
    assigned_trainer_id = SelectField("Assigned Trainer", coerce=int, validators=[Optional()])
    max_students = IntegerField(
        "Maximum Students", validators=[DataRequired(), NumberRange(min=1, max=500)]
    )
    start_date = DateField("Batch Start Date", validators=[DataRequired()])
    end_date = DateField("Batch End Date", validators=[DataRequired()])
    training_mode = SelectField(
        "Training Mode",
        choices=[("Online", "Online"), ("Offline", "Offline"), ("Hybrid", "Hybrid")],
        validators=[DataRequired()],
    )
    status = SelectField(
        "Batch Status",
        choices=[
            ("Upcoming", "Upcoming"),
            ("Ongoing", "Ongoing"),
            ("Completed", "Completed"),
            ("Cancelled", "Cancelled"),
        ],
        validators=[DataRequired()],
    )
    progress_percentage = IntegerField(
        "Progress (%)", validators=[InputRequired(), NumberRange(min=0, max=100)], default=0
    )

    def validate_end_date(self, field):
        if self.start_date.data and field.data and field.data < self.start_date.data:
            raise ValidationError("Batch end date cannot be earlier than start date.")


class ProgressReportForm(FlaskForm):
    """Batch progress report submission form."""

    report_date = DateField("Report Date", validators=[DataRequired()])
    topics_covered = TextAreaField("Topics Covered", validators=[DataRequired()])
    completion_percentage = IntegerField(
        "Completion Percentage (%)", validators=[InputRequired(), NumberRange(min=0, max=100)]
    )
    challenges = TextAreaField("Challenges / Notes", validators=[Optional()])


class TrainerAssignmentForm(FlaskForm):
    """Assign or reassign a trainer to a program or batch."""

    assignment_type = SelectField(
        "Assignment Scope",
        choices=[("Batch", "Batch"), ("Program", "Program")],
        validators=[DataRequired()],
    )
    trainer_id = SelectField("Trainer", coerce=int, validators=[DataRequired()])
    program_id = SelectField("Training Program", coerce=int, validators=[Optional()])
    batch_id = SelectField("Batch", coerce=int, validators=[Optional()])
    assigned_date = DateField("Assignment Date", validators=[DataRequired()])
    end_date = DateField("End Date", validators=[Optional()])
    workload_hours = IntegerField(
        "Weekly Workload Hours", validators=[DataRequired(), NumberRange(min=1, max=60)], default=10
    )
    notes = TextAreaField("Notes", validators=[Optional(), Length(max=500)])


class ScheduleForm(FlaskForm):
    """Create / Edit training session schedule form."""

    session_title = StringField("Session Title", validators=[DataRequired(), Length(max=150)])
    batch_id = SelectField("Batch", coerce=int, validators=[DataRequired()])
    trainer_id = SelectField("Trainer", coerce=int, validators=[DataRequired()])
    training_date = DateField("Training Date", validators=[DataRequired()])
    start_time = TimeField("Start Time", validators=[DataRequired()])
    end_time = TimeField("End Time", validators=[DataRequired()])
    location_or_link = StringField(
        "Location or Meeting Link", validators=[DataRequired(), Length(max=255)]
    )
    session_status = SelectField(
        "Session Status",
        choices=[
            ("Scheduled", "Scheduled"),
            ("Completed", "Completed"),
            ("Rescheduled", "Rescheduled"),
            ("Cancelled", "Cancelled"),
        ],
        validators=[DataRequired()],
    )
    notes = TextAreaField("Session Notes", validators=[Optional()])

    def validate_end_time(self, field):
        if self.start_time.data and field.data and field.data <= self.start_time.data:
            raise ValidationError("End time must be after start time.")


class AttendanceForm(FlaskForm):
    """Mark or update attendance for a training session."""

    schedule_id = SelectField("Training Session", coerce=int, validators=[DataRequired()])
    status = SelectField(
        "Attendance Status",
        choices=[
            ("Present", "Present"),
            ("Absent", "Absent"),
            ("Late", "Late"),
            ("Leave", "Leave"),
        ],
        validators=[DataRequired()],
    )
    check_in_time = TimeField("Check-In Time", validators=[Optional()])
    remarks = TextAreaField("Remarks", validators=[Optional(), Length(max=500)])


class StudentForm(FlaskForm):
    """Create / Edit student enrollment form."""

    full_name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email Address", validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField("Phone Number", validators=[DataRequired(), Length(min=7, max=25)])
    batch_id = SelectField("Assigned Batch", coerce=int, validators=[Optional()])
    enrollment_date = DateField("Enrollment Date", validators=[DataRequired()])
    course_status = SelectField(
        "Course Status",
        choices=[
            ("Enrolled", "Enrolled"),
            ("In Progress", "In Progress"),
            ("Completed", "Completed"),
            ("Dropped", "Dropped"),
        ],
        validators=[DataRequired()],
    )
    progress_percentage = IntegerField(
        "Progress (%)", validators=[InputRequired(), NumberRange(min=0, max=100)], default=0
    )
    notes = TextAreaField("Notes", validators=[Optional()])


class FeedbackForm(FlaskForm):
    """Collect student feedback and rating for a trainer."""

    batch_id = SelectField("Batch", coerce=int, validators=[DataRequired()])
    trainer_id = SelectField("Trainer", coerce=int, validators=[DataRequired()])
    student_id = SelectField("Student (Optional)", coerce=int, validators=[Optional()])
    reviewer_name = StringField("Reviewer Name (if external)", validators=[Optional(), Length(max=120)])
    rating = SelectField(
        "Rating (1 to 5)",
        choices=[
            (5, "5 - Excellent"),
            (4, "4 - Very Good"),
            (3, "3 - Good"),
            (2, "2 - Fair"),
            (1, "1 - Needs Improvement"),
        ],
        coerce=int,
        validators=[DataRequired()],
    )
    comments = TextAreaField("Comments", validators=[Optional(), Length(max=1000)])


class AnnouncementForm(FlaskForm):
    """Broadcast notification / announcement form."""

    target_role = SelectField(
        "Target Audience",
        choices=[
            ("all", "All Active Users"),
            ("trainer", "All Trainers"),
            ("manager", "All Managers"),
            ("admin", "All Admins"),
        ],
        validators=[DataRequired()],
    )
    category = SelectField(
        "Category",
        choices=[
            ("Announcement", "Announcement"),
            ("Schedule", "Schedule Update"),
            ("Session", "Session Reminder"),
            ("Completion", "Training Completion"),
        ],
        validators=[DataRequired()],
    )
    title = StringField("Title", validators=[DataRequired(), Length(max=150)])
    message = TextAreaField("Message", validators=[DataRequired(), Length(max=1000)])
