import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.repositories import (
    UserRepository, SchoolRepository, ClassRepository,
    StudentRepository
)


def test_repositories():
    db = SessionLocal()
    print("Testing repositories...")

    user_repo = UserRepository(db)
    school_repo = SchoolRepository(db)

    print("✅ Repository imports working!")
    db.close()


if __name__ == "__main__":
    test_repositories()
