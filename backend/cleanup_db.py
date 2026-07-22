"""Script to clean test data from database"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from sqlalchemy import text

db = SessionLocal()
try:
    # Disable FK checks to allow clean deletion
    db.execute(text("SET FOREIGN_KEY_CHECKS=0"))

    tables = ["grades", "grade_sheets", "reports", "uploads", "students", "classes", "schools"]
    for table in tables:
        result = db.execute(text(f"DELETE FROM {table}"))
        print(f"  {table}: {result.rowcount} rows deleted")

    # Delete test accounts
    test_emails = "('teacher@noqti.com', 'admin@noqti.com', 'newuser@test.com')"
    result = db.execute(text(f"DELETE FROM users WHERE email IN {test_emails}"))
    print(f"  users (test): {result.rowcount} rows deleted")

    db.execute(text("SET FOREIGN_KEY_CHECKS=1"))
    db.commit()

    print("\nCleanup complete!")
    print("\nRemaining users:")
    rows = db.execute(text("SELECT email, role FROM users")).fetchall()
    for row in rows:
        print(f"  - {row[0]} ({row[1]})")

except Exception as e:
    db.rollback()
    print(f"Error: {e}")
finally:
    db.close()
