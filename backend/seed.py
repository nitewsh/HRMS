from sqlalchemy.orm import Session
from backend.core.database import SessionLocal, Base, engine

# ✅ FIXED IMPORTS
from backend.db import Employee, AttendanceRecord

from datetime import datetime
import random


# =====================================================
# CREATE TABLES
# =====================================================

Base.metadata.create_all(bind=engine)


# =====================================================
# SAFE SEED FUNCTION
# =====================================================

def seed_data():
    db: Session = SessionLocal()

    try:
        # Prevent reseeding
        existing = db.query(Employee).first()
        if existing:
            print("Seed already exists. Skipping...")
            return

        print("Seeding database...")

        teams = ["AI Team", "Cloud Team", "HR Team"]
        roles = ["AI Engineer", "Backend Engineer", "HR Executive"]

        employees = []

        # ----------------------------
        # Create Employees
        # ----------------------------

        for i in range(1, 9):
            emp = Employee(
                name=f"Employee {i}",
                role=random.choice(roles),
                designation="Associate",
                team=random.choice(teams),
                region="India",
                manager_id=None,
                status="active",
                joining_date=datetime.utcnow()
            )

            db.add(emp)
            employees.append(emp)

        db.commit()

        # ----------------------------
        # Create Attendance Records
        # ----------------------------

        statuses = ["present", "absent", "leave", "wfh"]

        for emp in employees:
            for day in range(10, 18):
                status = random.choice(statuses)

                record = AttendanceRecord(
                    employee_id=emp.id,
                    date=datetime(2026, 2, day),
                    status=status,
                    hours_worked=8 if status == "present" else 0
                )

                db.add(record)

        db.commit()

        print("Seeding completed.")

    finally:
        db.close()
