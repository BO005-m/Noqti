import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.config import get_settings
from app.database import engine, SessionLocal, Base
from app.models import User, School, Class, Student, GradeSheet, Grade, Upload, Report

def test_connection():
    print("Testing database connection...")
    print(f"Database URL: {get_settings().DATABASE_URL}")
    
    try:
        # Test connection by creating tables (if not exists)
        Base.metadata.create_all(bind=engine)
        print("✅ Database connection successful!")
        
        # Test session
        db = SessionLocal()
        print("✅ Session created successfully!")
        
        # Close session
        db.close()
        print("✅ Test completed successfully!")
        return True
    except Exception as e:
        print(f"❌ Database test failed with error: {e}")
        return False

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
