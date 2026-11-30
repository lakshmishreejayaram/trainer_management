"""Database initialization and realistic sample data seeding."""

from datetime import date, datetime, time, timedelta

from extensions import db
from models import (
    ActivityLog,
    Attendance,
    Batch,
    Feedback,
    Notification,
    ProgressReport,
    Student,
    Trainer,
    TrainerAssignment,
    TrainingProgram,
    TrainingSchedule,
    User,
)
from utils.metrics import recalculate_trainer_performance


def seed_database(force: bool = False) -> bool:
    """Populate initial users and realistic sample data if database is empty."""
    if force:
        db.drop_all()
        db.create_all()
    else:
        db.create_all()
        if User.query.first() is not None:
            return False

    today = date.today()

    # 1. Users (Admin, Manager, Trainers)
    admin = User(
        username="admin",
        email="admin@trainerhub.com",
        full_name="Aarav Sharma",
        role="admin",
        is_active=True,
    )
    admin.set_password("Admin@123")

    manager = User(
        username="manager",
        email="manager@trainerhub.com",
        full_name="Priya Nair",
        role="manager",
        is_active=True,
    )
    manager.set_password("Manager@123")

    trainer_users_spec = [
        ("trainer1", "rohan.verma@trainerhub.com", "Rohan Verma", True),
        ("trainer2", "sneha.iyer@trainerhub.com", "Sneha Iyer", True),
        ("trainer3", "vikram.patel@trainerhub.com", "Vikram Patel", True),
        ("trainer4", "ananya.rao@trainerhub.com", "Ananya Rao", True),
        ("trainer5", "karan.mehta@trainerhub.com", "Karan Mehta", False),
    ]
    trainer_users = []
    for uname, email, fname, active in trainer_users_spec:
        u = User(
            username=uname,
            email=email,
            full_name=fname,
            role="trainer",
            is_active=active,
        )
        u.set_password("Trainer@123")
        trainer_users.append(u)

    db.session.add_all([admin, manager, *trainer_users])
    db.session.flush()

    # 2. Trainers
    trainers = [
        Trainer(
            trainer_code="TRN-0001",
            user_id=trainer_users[0].id,
            full_name="Rohan Verma",
            email="rohan.verma@trainerhub.com",
            phone="+91-9876543210",
            gender="Male",
            qualification="M.Tech Computer Science",
            specialization="Python & Backend Engineering",
            technical_skills="Python, Flask, Django, SQLAlchemy, PostgreSQL, REST APIs",
            years_of_experience=8,
            joining_date=today - timedelta(days=900),
            employment_type="Full-Time",
            availability_status="Available",
            account_status="Active",
            address="Indiranagar, Bengaluru",
        ),
        Trainer(
            trainer_code="TRN-0002",
            user_id=trainer_users[1].id,
            full_name="Sneha Iyer",
            email="sneha.iyer@trainerhub.com",
            phone="+91-9876543211",
            gender="Female",
            qualification="M.Sc Data Science",
            specialization="Data Science & AI",
            technical_skills="Python, Pandas, Scikit-Learn, SQL, PowerBI, Statistics",
            years_of_experience=6,
            joining_date=today - timedelta(days=620),
            employment_type="Full-Time",
            availability_status="Busy",
            account_status="Active",
            address="Adyar, Chennai",
        ),
        Trainer(
            trainer_code="TRN-0003",
            user_id=trainer_users[2].id,
            full_name="Vikram Patel",
            email="vikram.patel@trainerhub.com",
            phone="+91-9876543212",
            gender="Male",
            qualification="B.E. Information Technology",
            specialization="Cloud & DevOps",
            technical_skills="AWS, Docker, Kubernetes, Linux, Terraform, CI/CD",
            years_of_experience=9,
            joining_date=today - timedelta(days=1100),
            employment_type="Contract",
            availability_status="Available",
            account_status="Active",
            address="Satellite, Ahmedabad",
        ),
        Trainer(
            trainer_code="TRN-0004",
            user_id=trainer_users[3].id,
            full_name="Ananya Rao",
            email="ananya.rao@trainerhub.com",
            phone="+91-9876543213",
            gender="Female",
            qualification="MCA",
            specialization="Cybersecurity & Networking",
            technical_skills="Network Security, OWASP, Kali Linux, Python Scripting, SIEM",
            years_of_experience=5,
            joining_date=today - timedelta(days=400),
            employment_type="Part-Time",
            availability_status="On Leave",
            account_status="Active",
            address="Banjara Hills, Hyderabad",
        ),
        Trainer(
            trainer_code="TRN-0005",
            user_id=trainer_users[4].id,
            full_name="Karan Mehta",
            email="karan.mehta@trainerhub.com",
            phone="+91-9876543214",
            gender="Male",
            qualification="B.Tech Software Engineering",
            specialization="Java Enterprise",
            technical_skills="Java, Spring Boot, Hibernate, MySQL, Microservices",
            years_of_experience=7,
            joining_date=today - timedelta(days=800),
            employment_type="Freelance",
            availability_status="Unavailable",
            account_status="Inactive",
            address="Andheri West, Mumbai",
        ),
    ]
    db.session.add_all(trainers)
    db.session.flush()

    # 3. Training Programs
    programs = [
        TrainingProgram(
            program_code="PRG-0001",
            program_name="Full-Stack Python & Flask Bootcamp",
            description="End-to-end backend web development using Python, Flask, SQLAlchemy, and Bootstrap 5.",
            technology_domain="Python Web Development",
            duration_weeks=12,
            start_date=today - timedelta(days=45),
            end_date=today + timedelta(days=39),
            assigned_trainer_id=trainers[0].id,
            status="Active",
        ),
        TrainingProgram(
            program_code="PRG-0002",
            program_name="Applied Data Science & Analytics",
            description="Data wrangling, visualization, predictive modeling, and SQL analytics.",
            technology_domain="Data Science",
            duration_weeks=10,
            start_date=today - timedelta(days=30),
            end_date=today + timedelta(days=40),
            assigned_trainer_id=trainers[1].id,
            status="Active",
        ),
        TrainingProgram(
            program_code="PRG-0003",
            program_name="Cloud Infrastructure & DevOps Track",
            description="Containerization, orchestration, cloud architecture, and automated CI/CD pipelines.",
            technology_domain="Cloud & DevOps",
            duration_weeks=8,
            start_date=today + timedelta(days=7),
            end_date=today + timedelta(days=63),
            assigned_trainer_id=trainers[2].id,
            status="Planned",
        ),
        TrainingProgram(
            program_code="PRG-0004",
            program_name="Enterprise Application Security",
            description="Secure SDLC, OWASP Top 10, threat modeling, and penetration testing essentials.",
            technology_domain="Cybersecurity",
            duration_weeks=6,
            start_date=today - timedelta(days=90),
            end_date=today - timedelta(days=48),
            assigned_trainer_id=trainers[3].id,
            status="Completed",
        ),
    ]
    db.session.add_all(programs)
    db.session.flush()

    # 4. Batches
    batches = [
        Batch(
            batch_code="BAT-0001",
            batch_name="Python Flask Cohort - Morning",
            program_id=programs[0].id,
            assigned_trainer_id=trainers[0].id,
            max_students=25,
            start_date=today - timedelta(days=40),
            end_date=today + timedelta(days=35),
            training_mode="Online",
            status="Ongoing",
            progress_percentage=65,
        ),
        Batch(
            batch_code="BAT-0002",
            batch_name="Data Science Cohort - Alpha",
            program_id=programs[1].id,
            assigned_trainer_id=trainers[1].id,
            max_students=20,
            start_date=today - timedelta(days=25),
            end_date=today + timedelta(days=40),
            training_mode="Hybrid",
            status="Ongoing",
            progress_percentage=50,
        ),
        Batch(
            batch_code="BAT-0003",
            batch_name="DevOps Immersion - Batch 1",
            program_id=programs[2].id,
            assigned_trainer_id=trainers[2].id,
            max_students=30,
            start_date=today + timedelta(days=7),
            end_date=today + timedelta(days=63),
            training_mode="Online",
            status="Upcoming",
            progress_percentage=0,
        ),
        Batch(
            batch_code="BAT-0004",
            batch_name="AppSec Foundations - Q3",
            program_id=programs[3].id,
            assigned_trainer_id=trainers[3].id,
            max_students=20,
            start_date=today - timedelta(days=90),
            end_date=today - timedelta(days=48),
            training_mode="Offline",
            status="Completed",
            progress_percentage=100,
        ),
        Batch(
            batch_code="BAT-0005",
            batch_name="Python Flask Cohort - Weekend",
            program_id=programs[0].id,
            assigned_trainer_id=trainers[0].id,
            max_students=25,
            start_date=today - timedelta(days=15),
            end_date=today + timedelta(days=60),
            training_mode="Offline",
            status="Ongoing",
            progress_percentage=30,
        ),
    ]
    db.session.add_all(batches)
    db.session.flush()

    # 5. Trainer Assignments
    assignments = [
        TrainerAssignment(
            trainer_id=trainers[0].id,
            program_id=programs[0].id,
            assignment_type="Program",
            assigned_date=programs[0].start_date,
            end_date=programs[0].end_date,
            workload_hours=12,
            status="Active",
            assigned_by_id=admin.id,
            notes="Lead curriculum owner for Python Web track.",
        ),
        TrainerAssignment(
            trainer_id=trainers[0].id,
            program_id=programs[0].id,
            batch_id=batches[0].id,
            assignment_type="Batch",
            assigned_date=batches[0].start_date,
            end_date=batches[0].end_date,
            workload_hours=15,
            status="Active",
            assigned_by_id=admin.id,
        ),
        TrainerAssignment(
            trainer_id=trainers[0].id,
            program_id=programs[0].id,
            batch_id=batches[4].id,
            assignment_type="Batch",
            assigned_date=batches[4].start_date,
            end_date=batches[4].end_date,
            workload_hours=8,
            status="Active",
            assigned_by_id=admin.id,
        ),
        TrainerAssignment(
            trainer_id=trainers[1].id,
            program_id=programs[1].id,
            batch_id=batches[1].id,
            assignment_type="Batch",
            assigned_date=batches[1].start_date,
            end_date=batches[1].end_date,
            workload_hours=16,
            status="Active",
            assigned_by_id=admin.id,
        ),
        TrainerAssignment(
            trainer_id=trainers[2].id,
            program_id=programs[2].id,
            batch_id=batches[2].id,
            assignment_type="Batch",
            assigned_date=batches[2].start_date,
            end_date=batches[2].end_date,
            workload_hours=12,
            status="Active",
            assigned_by_id=admin.id,
        ),
        TrainerAssignment(
            trainer_id=trainers[3].id,
            program_id=programs[3].id,
            batch_id=batches[3].id,
            assignment_type="Batch",
            assigned_date=batches[3].start_date,
            end_date=batches[3].end_date,
            workload_hours=10,
            status="Completed",
            assigned_by_id=admin.id,
        ),
    ]
    db.session.add_all(assignments)

    # 6. Students
    student_specs = [
        ("STU-0001", "Aditi Kulkarni", "aditi.k@studenthub.com", "+91-9000011001", batches[0].id, "In Progress", 70),
        ("STU-0002", "Siddharth Joshi", "siddharth.j@studenthub.com", "+91-9000011002", batches[0].id, "In Progress", 65),
        ("STU-0003", "Meera Krishnan", "meera.k@studenthub.com", "+91-9000011003", batches[0].id, "In Progress", 68),
        ("STU-0004", "Rahul Deshmukh", "rahul.d@studenthub.com", "+91-9000011004", batches[0].id, "In Progress", 60),
        ("STU-0005", "Neha Gupta", "neha.g@studenthub.com", "+91-9000011005", batches[1].id, "In Progress", 55),
        ("STU-0006", "Arjun Menon", "arjun.m@studenthub.com", "+91-9000011006", batches[1].id, "In Progress", 50),
        ("STU-0007", "Divya Bansal", "divya.b@studenthub.com", "+91-9000011007", batches[1].id, "In Progress", 48),
        ("STU-0008", "Kabir Malhotra", "kabir.m@studenthub.com", "+91-9000011008", batches[2].id, "Enrolled", 0),
        ("STU-0009", "Pooja Shetty", "pooja.s@studenthub.com", "+91-9000011009", batches[2].id, "Enrolled", 0),
        ("STU-0010", "Nikhil Tiwari", "nikhil.t@studenthub.com", "+91-9000011010", batches[3].id, "Completed", 100),
        ("STU-0011", "Ritu Choudhary", "ritu.c@studenthub.com", "+91-9000011011", batches[3].id, "Completed", 100),
        ("STU-0012", "Varun Khanna", "varun.k@studenthub.com", "+91-9000011012", batches[4].id, "In Progress", 32),
        ("STU-0013", "Sanya Kapoor", "sanya.k@studenthub.com", "+91-9000011013", batches[4].id, "In Progress", 30),
    ]
    students = [
        Student(
            student_code=code,
            full_name=name,
            email=email,
            phone=phone,
            batch_id=bid,
            enrollment_date=today - timedelta(days=30),
            course_status=cstatus,
            progress_percentage=prog,
        )
        for code, name, email, phone, bid, cstatus, prog in student_specs
    ]
    db.session.add_all(students)
    db.session.flush()

    # 7. Training Schedules (past, today, upcoming)
    schedules = [
        TrainingSchedule(
            session_title="Flask Blueprints & SQLAlchemy ORM",
            batch_id=batches[0].id,
            trainer_id=trainers[0].id,
            training_date=today - timedelta(days=3),
            start_time=time(9, 30),
            end_time=time(11, 30),
            location_or_link="https://meet.trainerhub.local/flask-01",
            session_status="Completed",
        ),
        TrainingSchedule(
            session_title="WTForms Validation & CSRF Security",
            batch_id=batches[0].id,
            trainer_id=trainers[0].id,
            training_date=today - timedelta(days=1),
            start_time=time(9, 30),
            end_time=time(11, 30),
            location_or_link="https://meet.trainerhub.local/flask-02",
            session_status="Completed",
        ),
        TrainingSchedule(
            session_title="REST APIs & Error Handling",
            batch_id=batches[0].id,
            trainer_id=trainers[0].id,
            training_date=today,
            start_time=time(9, 30),
            end_time=time(11, 30),
            location_or_link="https://meet.trainerhub.local/flask-03",
            session_status="Scheduled",
        ),
        TrainingSchedule(
            session_title="Feature Engineering Workshop",
            batch_id=batches[1].id,
            trainer_id=trainers[1].id,
            training_date=today,
            start_time=time(14, 0),
            end_time=time(16, 0),
            location_or_link="Lab 3B / Hybrid Link",
            session_status="Scheduled",
        ),
        TrainingSchedule(
            session_title="Pandas DataFrames Deep Dive",
            batch_id=batches[1].id,
            trainer_id=trainers[1].id,
            training_date=today - timedelta(days=2),
            start_time=time(14, 0),
            end_time=time(16, 0),
            location_or_link="Lab 3B / Hybrid Link",
            session_status="Completed",
        ),
        TrainingSchedule(
            session_title="Deployment & Gunicorn Lab",
            batch_id=batches[0].id,
            trainer_id=trainers[0].id,
            training_date=today + timedelta(days=2),
            start_time=time(9, 30),
            end_time=time(11, 30),
            location_or_link="https://meet.trainerhub.local/flask-04",
            session_status="Scheduled",
        ),
        TrainingSchedule(
            session_title="Docker Container Fundamentals",
            batch_id=batches[2].id,
            trainer_id=trainers[2].id,
            training_date=today + timedelta(days=7),
            start_time=time(10, 0),
            end_time=time(12, 30),
            location_or_link="https://meet.trainerhub.local/devops-01",
            session_status="Scheduled",
        ),
        TrainingSchedule(
            session_title="OWASP Top 10 Wrap-up",
            batch_id=batches[3].id,
            trainer_id=trainers[3].id,
            training_date=today - timedelta(days=50),
            start_time=time(11, 0),
            end_time=time(13, 0),
            location_or_link="Room 204 - Main Campus",
            session_status="Completed",
        ),
    ]
    db.session.add_all(schedules)
    db.session.flush()

    # 8. Attendance records
    attendance_rows = [
        Attendance(
            schedule_id=schedules[0].id,
            trainer_id=trainers[0].id,
            attendance_date=schedules[0].training_date,
            check_in_time=time(9, 25),
            status="Present",
            remarks="On time",
            marked_by_id=admin.id,
        ),
        Attendance(
            schedule_id=schedules[1].id,
            trainer_id=trainers[0].id,
            attendance_date=schedules[1].training_date,
            check_in_time=time(9, 40),
            status="Late",
            remarks="Delayed 10 mins due to network",
            marked_by_id=admin.id,
        ),
        Attendance(
            schedule_id=schedules[2].id,
            trainer_id=trainers[0].id,
            attendance_date=today,
            check_in_time=time(9, 28),
            status="Present",
            remarks="Session underway",
            marked_by_id=trainer_users[0].id,
        ),
        Attendance(
            schedule_id=schedules[3].id,
            trainer_id=trainers[1].id,
            attendance_date=today,
            check_in_time=time(13, 55),
            status="Present",
            remarks="Checked in early",
            marked_by_id=trainer_users[1].id,
        ),
        Attendance(
            schedule_id=schedules[4].id,
            trainer_id=trainers[1].id,
            attendance_date=schedules[4].training_date,
            check_in_time=time(13, 58),
            status="Present",
            marked_by_id=admin.id,
        ),
        Attendance(
            schedule_id=schedules[7].id,
            trainer_id=trainers[3].id,
            attendance_date=schedules[7].training_date,
            check_in_time=time(11, 0),
            status="Present",
            marked_by_id=admin.id,
        ),
    ]
    db.session.add_all(attendance_rows)

    # 9. Feedback
    feedback_rows = [
        Feedback(
            trainer_id=trainers[0].id,
            batch_id=batches[0].id,
            student_id=students[0].id,
            rating=5,
            comments="Clear explanations of SQLAlchemy relationships and live debugging.",
        ),
        Feedback(
            trainer_id=trainers[0].id,
            batch_id=batches[0].id,
            student_id=students[1].id,
            rating=4,
            comments="Very practical examples; would love even more unit testing demos.",
        ),
        Feedback(
            trainer_id=trainers[1].id,
            batch_id=batches[1].id,
            student_id=students[4].id,
            rating=5,
            comments="Great hands-on Pandas exercises and real datasets.",
        ),
        Feedback(
            trainer_id=trainers[3].id,
            batch_id=batches[3].id,
            student_id=students[9].id,
            rating=5,
            comments="Thorough OWASP walkthrough and lab guidance.",
        ),
    ]
    db.session.add_all(feedback_rows)

    # 10. Progress Reports
    progress_rows = [
        ProgressReport(
            batch_id=batches[0].id,
            trainer_id=trainers[0].id,
            report_date=today - timedelta(days=1),
            topics_covered="Completed Flask Blueprints, SQLAlchemy Models, WTForms & CSRF protection.",
            completion_percentage=65,
            challenges="A few learners needed extra review on many-to-one foreign keys.",
        ),
        ProgressReport(
            batch_id=batches[1].id,
            trainer_id=trainers[1].id,
            report_date=today - timedelta(days=2),
            topics_covered="Exploratory data analysis with Pandas and Matplotlib.",
            completion_percentage=50,
            challenges="None.",
        ),
    ]
    db.session.add_all(progress_rows)

    # 11. Notifications & Activity Logs
    notifs = [
        Notification(
            user_id=trainer_users[0].id,
            title="Upcoming Session Today",
            message="You have 'REST APIs & Error Handling' scheduled today at 09:30.",
            category="Session",
            link_url="/schedules",
        ),
        Notification(
            user_id=trainer_users[1].id,
            title="Upcoming Session Today",
            message="You have 'Feature Engineering Workshop' scheduled today at 14:00.",
            category="Session",
            link_url="/schedules",
        ),
        Notification(
            user_id=admin.id,
            title="Platform Initialized",
            message="Sample trainers, programs, batches, and schedules are ready.",
            category="Announcement",
            link_url="/dashboard",
        ),
    ]
    db.session.add_all(notifs)

    activities = [
        ActivityLog(
            user_id=admin.id,
            action="Created",
            entity_type="TrainingProgram",
            entity_id=programs[0].id,
            description="Initialized Full-Stack Python & Flask Bootcamp program.",
        ),
        ActivityLog(
            user_id=admin.id,
            action="Assigned",
            entity_type="TrainerAssignment",
            entity_id=batches[0].id,
            description="Assigned Rohan Verma to Python Flask Cohort - Morning.",
        ),
        ActivityLog(
            user_id=trainer_users[0].id,
            action="Submitted",
            entity_type="ProgressReport",
            entity_id=batches[0].id,
            description="Rohan Verma submitted progress report (65%) for Python Flask Cohort - Morning.",
        ),
    ]
    db.session.add_all(activities)
    db.session.flush()

    # 12. Performance snapshots
    for trainer in trainers:
        recalculate_trainer_performance(trainer.id)

    db.session.commit()
    return True


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        created = seed_database(force=True)
        print("Database initialized and seeded." if created else "Database already populated.")
