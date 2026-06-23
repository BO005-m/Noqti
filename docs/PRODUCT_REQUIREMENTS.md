# Noqti | نقطي - Product Requirements Document

## 1. Product Requirements

### Vision
Build an AI-powered platform that transforms handwritten/printed grade sheets into actionable reports for Moroccan schools.

### Mission
Simplify grade management for Moroccan educators by automating data entry, analysis, and reporting.

### Core Values
- Simplicity for non-technical users
- Accuracy in OCR processing
- Localization for Moroccan context (Arabic/French)
- Data security and privacy

### Success Metrics
- 85% OCR accuracy rate
- 50+ schools using MVP in 6 months
- 70% user retention after 30 days
- Time savings of 5+ hours/week per teacher

---

## 2. Roles

| Role | Description |
|------|-------------|
| Teacher | Uploads images, validates data, views reports |
| School Admin | Manages classes, teachers, and school-wide analytics |
| Super Admin | System maintenance, user management, billing |

---

## 3. MVP Scope

### In Scope
- User authentication (email/password)
- Image upload (PNG, JPG, PDF)
- Basic OCR extraction (grades, student names)
- Data validation interface
- Basic analytics (class averages, grade distribution)
- Simple PDF report generation

### Out of Scope
- Advanced AI model training
- Mobile app
- Integration with school systems
- Payment processing
- Multi-language OCR (focus on Arabic/French first)

---

## 4. User Journeys

### Teacher Journey
1. **Login** - Access platform with credentials
2. **Upload** - Select grade sheet image from device
3. **Review OCR** - Verify extracted data, correct errors
4. **Analyze** - View class performance dashboards
5. **Generate** - Download PDF report for students/parents

### School Admin Journey
1. **Onboard Teachers** - Invite and manage teacher accounts
2. **School Overview** - View aggregated analytics across classes
3. **Monitor Usage** - Track platform adoption and performance

---

## 5. Features by Priority

### High Priority
- User authentication & authorization
- Image upload with preview
- OCR extraction engine
- Data validation & editing
- Basic analytics dashboard
- PDF report generation

### Medium Priority
- Class/student management
- Historical data comparison
- Shareable reports
- Batch image processing

### Low Priority
- Mobile-responsive design (nice to have for MVP)
- Notifications system
- API integrations
- Advanced analytics

---

## 6. Database Entities

### User
```
- id (UUID)
- email (string, unique)
- password_hash (string)
- name (string)
- role (enum: TEACHER, ADMIN, SUPER_ADMIN)
- school_id (FK to School)
- created_at (datetime)
- updated_at (datetime)
```

### School
```
- id (UUID)
- name (string)
- address (string)
- city (string)
- created_at (datetime)
```

### Class
```
- id (UUID)
- name (string)
- school_id (FK to School)
- teacher_id (FK to User)
- academic_year (string)
- created_at (datetime)
```

### Student
```
- id (UUID)
- name (string)
- class_id (FK to Class)
- created_at (datetime)
```

### GradeSheet
```
- id (UUID)
- class_id (FK to Class)
- uploaded_by (FK to User)
- image_url (string)
- status (enum: UPLOADED, PROCESSING, VALIDATED, ERROR)
- extracted_data (JSON)
- created_at (datetime)
```

### Grade
```
- id (UUID)
- student_id (FK to Student)
- grade_sheet_id (FK to GradeSheet)
- subject (string)
- score (float)
- max_score (float)
- created_at (datetime)
```

---

## 7. Platform Architecture

### Tech Stack
- **Frontend**: React.js + Tailwind CSS (for Arabic/French support)
- **Backend**: Node.js + Express.js or Python + FastAPI
- **OCR**: Tesseract.js (browser-based) or Google Cloud Vision (server-side)
- **Database**: PostgreSQL
- **Storage**: Cloud storage (AWS S3 or local for MVP)
- **Hosting**: Vercel (frontend) + Render/Heroku (backend)

### Architecture Diagram
```
┌─────────────────┐
│   Frontend      │
│   (React.js)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Backend API   │
│  (Express.js)   │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌─────────┐
│  DB    │ │  OCR    │
│(Postgres)│(Service) │
└────────┘ └─────────┘
```

### Data Flow
1. Teacher uploads image → Frontend
2. Frontend sends image to Backend
3. Backend stores image and triggers OCR
4. OCR returns extracted data
5. Teacher validates data
6. Data saved to Database
7. Analytics generated from Database
8. Report generated and downloaded
