# Noqti - نقطي 📚

من الصورة إلى التقرير

## Stack
- **Frontend**: HTML, CSS, JavaScript
- **Backend**: Python, FastAPI
- **Database**: MySQL
- **OCR**: Tesseract
- **PDF Generation**: WeasyPrint

## Setup Instructions

### Prerequisites
1. Python 3.11+
2. MySQL Server (running locally on port 3306)
3. Tesseract OCR installed on your system (for OCR functionality)

### Backend Setup

1. **Create MySQL Database**:
   ```sql
   CREATE DATABASE noqti;
   ```

2. **Configure Environment Variables**:
   Copy `backend/.env.example` to `backend/.env` and update the values!

   ```env
   # Database
   DATABASE_URL=mysql+pymysql://root:@localhost:3306/noqti

   # Security
   SECRET_KEY=your-secret-key-change-in-production-please!
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=60

   # Cloudinary (can use mock values for testing)
   CLOUDINARY_CLOUD_NAME=demo-cloud
   CLOUDINARY_API_KEY=1234567890
   CLOUDINARY_API_SECRET=abcdef1234567890
   ```

3. **Install Backend Dependencies**:
   ```powershell
   cd backend
   .\venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. **Seed Database (Optional)**:
   ```powershell
   .\venv\Scripts\python.exe seed.py
   ```

5. **Run Backend**:
   ```powershell
   .\venv\Scripts\python.exe -m uvicorn app.main:app --reload
   ```
   Backend is now running at http://localhost:8000

### Frontend Setup
No installation needed! Just open `frontend/index.html` in your browser!

## API Documentation
Once backend is running, go to http://localhost:8000/docs for Swagger UI!
