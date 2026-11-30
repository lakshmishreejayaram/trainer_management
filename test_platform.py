"""Automated integration tests covering auth, RBAC, CRUD, conflicts, metrics, and exports."""

from datetime import date, time, timedelta
import pytest

from app import create_app
from extensions import db
from models import (
    Attendance,
    Batch,
    Feedback,
    Student,
    Trainer,
    TrainerPerformance,
    TrainingProgram,
    TrainingSchedule,
    User,
)
from seed import seed_database


@pytest.fixture()
def app():
    application = create_app("testing")
    with application.app_context():
        seed_database(force=True)
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def login_as(client, username: str, password: str):
    return client.post(
        "/login",
        data={"username": username, "password": password},
        follow_redirects=True,
    )


def test_login_logout_and_rbac(client):
    # Unauthenticated redirect
    res = client.get("/dashboard")
    assert res.status_code == 302
    assert "/login" in res.headers["Location"]

    # Login as Trainer -> blocked from Admin user management and Trainers directory
    res = login_as(client, "trainer1", "Trainer@123")
    assert res.status_code == 200
    assert b"Welcome back" in res.data

    assert client.get("/users").status_code == 403
    assert client.get("/trainers/create").status_code == 403
    assert client.get("/reports/").status_code == 403

    # Trainer can access own profile, forbidden from another trainer's profile
    with client.application.app_context():
        t1 = Trainer.query.filter_by(trainer_code="TRN-0001").first()
        t2 = Trainer.query.filter_by(trainer_code="TRN-0002").first()
        assert client.get(f"/trainers/{t1.id}").status_code == 200
        assert client.get(f"/trainers/{t2.id}").status_code == 403

    # Login as Manager -> can view reports & trainers, blocked from user management & mutations
    client.post("/logout", follow_redirects=True)
    res = login_as(client, "manager", "Manager@123")
    assert res.status_code == 200
    assert client.get("/reports/").status_code == 200
    assert client.get("/trainers/").status_code == 200
    assert client.get("/users").status_code == 403
    assert client.get("/trainers/create").status_code == 403


def test_admin_crud_trainers_programs_batches_students(client):
    login_as(client, "admin", "Admin@123")

    # Dashboard loads with dynamic metrics
    dash = client.get("/dashboard")
    assert dash.status_code == 200
    assert b"Operations Dashboard" in dash.data

    # Create Trainer
    res = client.post(
        "/trainers/create",
        data={
            "full_name": "Meenakshi Sundaram",
            "email": "meenakshi@trainerhub.com",
            "phone": "+91-9888877777",
            "gender": "Female",
            "qualification": "M.Tech",
            "specialization": "Java & Spring",
            "technical_skills": "Java, Spring Boot, SQL",
            "years_of_experience": 6,
            "joining_date": date.today().strftime("%Y-%m-%d"),
            "employment_type": "Full-Time",
            "availability_status": "Available",
            "account_status": "Active",
            "address": "Pune",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Meenakshi Sundaram" in res.data

    # Create Program
    res = client.post(
        "/programs/create",
        data={
            "program_name": "Enterprise Java Microservices",
            "description": "Spring Boot and distributed systems.",
            "technology_domain": "Java",
            "duration_weeks": 8,
            "start_date": date.today().strftime("%Y-%m-%d"),
            "end_date": (date.today() + timedelta(days=56)).strftime("%Y-%m-%d"),
            "assigned_trainer_id": 0,
            "status": "Active",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Enterprise Java Microservices" in res.data

    with client.application.app_context():
        prog = TrainingProgram.query.filter_by(program_name="Enterprise Java Microservices").first()
        trainer = Trainer.query.filter_by(email="meenakshi@trainerhub.com").first()
        assert prog is not None
        assert trainer is not None

        # Create Batch
        res = client.post(
            "/batches/create",
            data={
                "batch_name": "Java Spring Cohort 1",
                "program_id": prog.id,
                "assigned_trainer_id": trainer.id,
                "max_students": 1,
                "start_date": date.today().strftime("%Y-%m-%d"),
                "end_date": (date.today() + timedelta(days=50)).strftime("%Y-%m-%d"),
                "training_mode": "Online",
                "status": "Ongoing",
                "progress_percentage": 10,
            },
            follow_redirects=True,
        )
        assert res.status_code == 200
        assert b"Java Spring Cohort 1" in res.data

        batch = Batch.query.filter_by(batch_name="Java Spring Cohort 1").first()
        assert batch is not None

        # Enroll Student 1 (succeeds)
        res = client.post(
            "/students/create",
            data={
                "full_name": "Student One",
                "email": "student1@example.com",
                "phone": "+91-9111111111",
                "batch_id": batch.id,
                "enrollment_date": date.today().strftime("%Y-%m-%d"),
                "course_status": "Enrolled",
                "progress_percentage": 0,
            },
            follow_redirects=True,
        )
        assert res.status_code == 200
        assert Student.query.filter_by(email="student1@example.com").first() is not None

        # Enroll Student 2 into full batch (blocked by capacity=1)
        res = client.post(
            "/students/create",
            data={
                "full_name": "Student Two",
                "email": "student2@example.com",
                "phone": "+91-9222222222",
                "batch_id": batch.id,
                "enrollment_date": date.today().strftime("%Y-%m-%d"),
                "course_status": "Enrolled",
                "progress_percentage": 0,
            },
            follow_redirects=True,
        )
        assert b"full capacity" in res.data
        assert Student.query.filter_by(email="student2@example.com").first() is None


def test_schedule_conflict_detection_and_attendance_and_exports(client):
    login_as(client, "admin", "Admin@123")

    with client.application.app_context():
        trainer = Trainer.query.filter_by(trainer_code="TRN-0001").first()
        batch = Batch.query.filter_by(batch_code="BAT-0001").first()
        target_day = (date.today() + timedelta(days=10)).strftime("%Y-%m-%d")

        # Create initial session
        res = client.post(
            "/schedules/create",
            data={
                "session_title": "SQLAlchemy Deep Dive",
                "batch_id": batch.id,
                "trainer_id": trainer.id,
                "training_date": target_day,
                "start_time": "10:00",
                "end_time": "12:00",
                "location_or_link": "https://meet.local/sa",
                "session_status": "Scheduled",
            },
            follow_redirects=True,
        )
        assert res.status_code == 200
        assert TrainingSchedule.query.filter_by(session_title="SQLAlchemy Deep Dive").count() == 1

        # Overlapping session should be blocked
        res = client.post(
            "/schedules/create",
            data={
                "session_title": "Overlapping Session",
                "batch_id": batch.id,
                "trainer_id": trainer.id,
                "training_date": target_day,
                "start_time": "11:00",
                "end_time": "13:00",
                "location_or_link": "https://meet.local/overlap",
                "session_status": "Scheduled",
            },
            follow_redirects=True,
        )
        assert b"conflict" in res.data.lower()
        assert TrainingSchedule.query.filter_by(session_title="Overlapping Session").count() == 0

        # Mark attendance on created session
        sched = TrainingSchedule.query.filter_by(session_title="SQLAlchemy Deep Dive").first()
        res = client.post(
            "/attendance/mark",
            data={
                "schedule_id": sched.id,
                "status": "Present",
                "check_in_time": "09:58",
                "remarks": "Ready on time",
            },
            follow_redirects=True,
        )
        assert res.status_code == 200
        assert Attendance.query.filter_by(schedule_id=sched.id, trainer_id=trainer.id).first() is not None

        # Submit feedback and verify performance score updates
        res = client.post(
            "/feedback/create",
            data={
                "batch_id": batch.id,
                "trainer_id": trainer.id,
                "student_id": 0,
                "reviewer_name": "Test Reviewer",
                "rating": 5,
                "comments": "Excellent mentoring",
            },
            follow_redirects=True,
        )
        assert res.status_code == 200
        assert Feedback.query.filter_by(reviewer_name="Test Reviewer").first() is not None
        perf = TrainerPerformance.query.filter_by(
            trainer_id=trainer.id, evaluation_period="Overall"
        ).first()
        assert perf is not None and perf.overall_score > 0

    # Reports HTML, CSV, and PDF exports
    for rtype in [
        "trainer_details",
        "trainer_availability",
        "trainer_assignments",
        "training_schedules",
        "attendance",
        "batch_progress",
        "trainer_performance",
        "student_feedback",
    ]:
        html_res = client.get(f"/reports/?type={rtype}")
        assert html_res.status_code == 200

    csv_res = client.get("/reports/?type=trainer_performance&export=csv")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.content_type
    assert b"Overall Score" in csv_res.data

    pdf_res = client.get("/reports/?type=trainer_details&export=pdf")
    assert pdf_res.status_code == 200
    assert "application/pdf" in pdf_res.content_type
    assert pdf_res.data.startswith(b"%PDF")


def test_assignments_progress_notifications_and_calendar_views(client):
    login_as(client, "admin", "Admin@123")

    with client.application.app_context():
        t1 = Trainer.query.filter_by(trainer_code="TRN-0001").first()
        t3 = Trainer.query.filter_by(trainer_code="TRN-0003").first()
        b1 = Batch.query.filter_by(batch_code="BAT-0001").first()

        # Assign trainer 3 to batch 1 (replaces active assignment cleanly)
        res = client.post(
            "/assignments/create",
            data={
                "assignment_type": "Batch",
                "trainer_id": t3.id,
                "program_id": b1.program_id,
                "batch_id": b1.id,
                "assigned_date": date.today().strftime("%Y-%m-%d"),
                "workload_hours": 14,
                "notes": "Backup lead assignment",
            },
            follow_redirects=True,
        )
        assert res.status_code == 200
        assert b"Trainer assignment saved" in res.data

        # Workload page
        assert client.get("/assignments/workload").status_code == 200

        # Schedule daily/weekly/monthly views
        for view in ["daily", "weekly", "monthly"]:
            assert client.get(f"/schedules/?view={view}").status_code == 200

        # Broadcast announcement
        res = client.post(
            "/notifications/announce",
            data={
                "target_role": "all",
                "category": "Announcement",
                "title": "Q4 Review Meeting",
                "message": "Please finalize all batch progress reports by Friday.",
            },
            follow_redirects=True,
        )
        assert res.status_code == 200
        assert b"Announcement sent" in res.data

        # Toggle trainer status (deactivate & reactivate)
        res = client.post(f"/trainers/{t1.id}/toggle-status", follow_redirects=True)
        assert res.status_code == 200
        assert b"deactivated" in res.data
        res = client.post(f"/trainers/{t1.id}/toggle-status", follow_redirects=True)
        assert res.status_code == 200
        assert b"activated" in res.data

    # Trainer submits progress report on own batch
    client.post("/logout", follow_redirects=True)
    login_as(client, "trainer2", "Trainer@123")
    with client.application.app_context():
        b2 = Batch.query.filter_by(batch_code="BAT-0002").first()
        res = client.post(
            f"/batches/{b2.id}/progress",
            data={
                "report_date": date.today().strftime("%Y-%m-%d"),
                "topics_covered": "Completed model evaluation & cross-validation",
                "completion_percentage": 75,
                "challenges": "None",
            },
            follow_redirects=True,
        )
        assert res.status_code == 200
        assert b"Training progress report submitted" in res.data
        assert client.get("/notifications/").status_code == 200
        assert client.post("/notifications/read-all", follow_redirects=True).status_code == 200

