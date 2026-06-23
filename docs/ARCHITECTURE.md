# Noqti Platform - Software Architecture

## 1. Folder Structure

```
noqti/
├── frontend/
│   ├── index.html
│   ├── css/
│   │   ├── main.css
│   │   ├── rtl.css
│   │   └── components/
│   │       ├── buttons.css
│   │       ├── forms.css
│   │       └── cards.css
│   ├── js/
│   │   ├── main.js
│   │   ├── api.js
│   │   ├── auth.js
│   │   └── pages/
│   │       ├── landing.js
│   │       ├── login.js
│   │       ├── dashboard.js
│   │       ├── upload.js
│   │       ├── validation.js
│   │       ├── analytics.js
│   │       ├── reports.js
│   │       └── settings.js
│   ├── assets/
│   │   ├── images/
│   │   └── fonts/
│   └── pages/
│       ├── index.html
│       ├── login.html
│       ├── dashboard.html
│       ├── upload.html
│       ├── validation.html
│       ├── analytics.html
│       ├── reports.html
│       └── settings.html
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── school.py
│   │   │   ├── class_.py
│   │   │   ├── student.py
│   │   │   ├── grade_sheet.py
│   │   │   └── grade.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── school.py
│   │   │   ├── class_.py
│   │   │   ├── student.py
│   │   │   ├── grade_sheet.py
│   │   │   └── grade.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── users.py
│   │   │   ├── schools.py
│   │   │   ├── classes.py
│   │   │   ├── students.py
│   │   │   ├── grade_sheets.py
│   │   │   ├── grades.py
│   │   │   ├── analytics.py
│   │   │   └── reports.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── ocr_service.py
│   │   │   ├── cloudinary_service.py
│   │   │   ├── analytics_service.py
│   │   │   └── report_service.py
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── security.py
│   │       └── dependencies.py
│   ├── requirements.txt
│   └── .env
├── database/
│   └── migrations/
│       └── init.sql
├── docs/
│   ├── PRODUCT_REQUIREMENTS.md
│   ├── UX_UI_DESIGN.md
│   └── ARCHITECTURE.md
└── README.md
```

---

## 2. Architecture Overview

### High-Level Diagram
```
┌─────────────────┐         ┌─────────────────┐
│   Frontend      │  HTTP   │   Backend       │
│   (HTML/CSS/JS) │◄───────►│  (FastAPI)      │
│                 │         │                 │
└─────────────────┘         └────────┬────────┘
                                     │
                        ┌────────────┼────────────┐
                        ▼            ▼            ▼
                   ┌─────────┐  ┌──────────┐  ┌─────────┐
                   │PostgreSQL│  │ Cloudinary│  │  OCR    │
                   │ Database│  │  Storage  │  │ Service │
                   └─────────┘  └──────────┘  └─────────┘
```

### Layers
1. **Presentation Layer**: Frontend (HTML/CSS/JS)
2. **API Layer**: FastAPI endpoints
3. **Service Layer**: Business logic (OCR, analytics, reports)
4. **Data Layer**: PostgreSQL models
5. **External Services**: Cloudinary, OCR

---

## 3. API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `GET /api/auth/me` - Get current user

### Users
- `GET /api/users/` - List users (admin)
- `GET /api/users/{user_id}` - Get user by ID
- `PUT /api/users/{user_id}` - Update user
- `DELETE /api/users/{user_id}` - Delete user (admin)

### Schools
- `GET /api/schools/` - List schools
- `POST /api/schools/` - Create school (admin)
- `GET /api/schools/{school_id}` - Get school
- `PUT /api/schools/{school_id}` - Update school
- `DELETE /api/schools/{school_id}` - Delete school

### Classes
- `GET /api/classes/` - List classes
- `POST /api/classes/` - Create class
- `GET /api/classes/{class_id}` - Get class
- `PUT /api/classes/{class_id}` - Update class
- `DELETE /api/classes/{class_id}` - Delete class

### Students
- `GET /api/classes/{class_id}/students` - List students in class
- `POST /api/classes/{class_id}/students` - Add student
- `PUT /api/students/{student_id}` - Update student
- `DELETE /api/students/{student_id}` - Delete student

### Grade Sheets
- `GET /api/grade-sheets/` - List grade sheets
- `POST /api/grade-sheets/` - Upload grade sheet
- `GET /api/grade-sheets/{sheet_id}` - Get grade sheet
- `PUT /api/grade-sheets/{sheet_id}` - Update (validate) grade sheet
- `DELETE /api/grade-sheets/{sheet_id}` - Delete grade sheet

### Grades
- `GET /api/grade-sheets/{sheet_id}/grades` - List grades
- `POST /api/grade-sheets/{sheet_id}/grades` - Add grade
- `PUT /api/grades/{grade_id}` - Update grade
- `DELETE /api/grades/{grade_id}` - Delete grade

### Analytics
- `GET /api/analytics/class/{class_id}` - Class analytics
- `GET /api/analytics/school/{school_id}` - School analytics

### Reports
- `POST /api/reports/generate` - Generate report
- `GET /api/reports/{report_id}` - Download report

---

## 4. Authentication

### Technology
- **JWT (JSON Web Tokens)** for stateless authentication
- **bcrypt** for password hashing
- **OAuth2 PasswordBearer** flow

### Flow
1. User sends `POST /api/auth/login` with email/password
2. Backend verifies credentials and returns access token
3. Frontend stores token in `localStorage`
4. Token included in `Authorization: Bearer <token>` header for all subsequent requests
5. Backend validates token on each request

### Token Structure
```json
{
  "sub": "user-uuid",
  "email": "user@example.com",
  "role": "TEACHER",
  "exp": 1718955492
}
```

---

## 5. Deployment

### Frontend
- **Hosting**: Vercel, Netlify, or GitHub Pages
- **Build**: Static files (no build step needed for plain HTML/CSS/JS)

### Backend
- **Hosting**: Render, Heroku, or DigitalOcean
- **Process Manager**: Gunicorn + Uvicorn workers
- **Environment Variables**: `.env` file with:
  - `DATABASE_URL`
  - `CLOUDINARY_URL`
  - `SECRET_KEY`
  - `OCR_API_KEY` (if using external OCR)

### Database
- **Hosting**: Supabase, AWS RDS, or Render PostgreSQL
- **Migrations**: SQL scripts in `database/migrations/`

### CI/CD (Optional)
- GitHub Actions for automatic deployment
- Run tests on push

---

## 6. Security

### Application Security
- **Password Hashing**: bcrypt with work factor 12
- **JWT**: Short-lived access tokens (1 hour)
- **CORS**: Restrict to frontend domain
- **Input Validation**: Pydantic schemas for all API inputs
- **SQL Injection Protection**: SQLAlchemy ORM

### Data Security
- **HTTPS Everywhere**: Enforce TLS 1.2+
- **Sensitive Data**: Never log passwords or tokens
- **Cloudinary**: Signed URLs for secure uploads
- **Database**: Encrypted at rest

### Compliance
- **GDPR**: Data minimization, user data export/delete
- **School Data**: Role-based access control (teachers only see their classes)
