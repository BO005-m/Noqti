from app.main import app
from app.config import get_settings

print("Settings loaded!")
print("DATABASE_URL:", get_settings().DATABASE_URL)
print("App created successfully!")
