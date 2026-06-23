# Noqti - UX/UI Design Document

## Design Principles
- **Simplicity First**: Minimal, clean interface for non-technical users
- **Right-to-Left (RTL) Support**: Full RTL for Arabic, LTR for French
- **Accessibility**: WCAG 2.1 AA compliant
- **Localization**: Moroccan context, dual-language throughout

---

## Design System

### Colors
| Category | Color | Hex | Usage |
|----------|-------|-----|-------|
| Primary | Deep Blue | #1E3A8A | Main brand, buttons |
| Secondary | Teal | #0D9488 | Accent, highlights |
| Success | Green | #10B981 | Validation success |
| Warning | Amber | #F59E0B | Warnings |
| Error | Red | #EF4444 | Errors |
| Background | Off-white | #F9FAFB | Page backgrounds |
| Surface | White | #FFFFFF | Cards, components |
| Text Dark | Slate 900 | #0F172A | Headings |
| Text Light | Slate 600 | #475569 | Body text |

### Typography
- **Headings**: Cairo (Arabic) + Inter (French)
- **Body**: Cairo (Arabic) + Inter (French)
- **Scale**: 12px, 14px, 16px, 18px, 24px, 32px, 48px

### Spacing
- Base unit: 4px
- Scale: 4px, 8px, 12px, 16px, 24px, 32px, 48px, 64px

### Border Radius
- Small: 4px
- Medium: 8px
- Large: 16px
- Full: 9999px

---

## Wireframes

### 1. Landing Page
- Hero section with tagline: "من الصورة إلى التقرير"
- 3-step workflow: Upload → Validate → Generate
- Features grid
- Testimonials (teachers/schools)
- CTA buttons: "ابدأ الآن" / "Commencer"
- Footer with links

### 2. Login Page
- Clean centered layout
- Language toggle (AR/FR)
- Email/Password inputs
- "Forgot password" link
- Login button
- Sign up link

### 3. Dashboard
- Sidebar navigation
- Welcome section
- Quick stats: Total classes, Students, Grade sheets processed
- Recent activity feed
- Quick actions (Upload, View reports)

### 4. Upload Page
- Drag & drop zone
- File selection button
- Preview area
- Supported formats info
- Upload button

### 5. Validation Page
- Two-panel layout: Image left, Data right
- Editable table with extracted data
- "Approve" and "Edit" buttons
- Save changes button

### 6. Analytics Page
- Class selector dropdown
- Grade distribution chart
- Class average trend
- Top/bottom performers
- Filter by subject/date

### 7. Reports Page
- Report templates gallery
- Generate report form
- Preview section
- Download button (PDF)
- Share link option

### 8. Settings Page
- Profile info (name, email)
- Language preferences
- Password change
- Class/student management (Admin)
- School settings (Admin)

---

## Sidebar Layout (Main App)
```
┌─────────────────────────────────────────────────┐
│  [Logo] Noqti | نقطي          [Language Toggle] │
├──────────────────┬──────────────────────────────┤
│                  │                              │
│  📊 Dashboard    │      Main Content Area       │
│  📤 Upload       │                              │
│  ✅ Validation   │                              │
│  📈 Analytics    │                              │
│  📄 Reports      │                              │
│  ⚙️ Settings     │                              │
│                  │                              │
│  [User Profile]  │                              │
└──────────────────┴──────────────────────────────┘
```

---

## User Flow

```
Landing Page
    ↓
Login/Signup
    ↓
Dashboard
    ↓
[Option 1] Upload → Validation → Analytics → Reports
    ↓
[Option 2] View existing Analytics/Reports
    ↓
Settings (if needed)
```

---

## Component Library

### Buttons
- Primary: Solid, rounded, full-width options
- Secondary: Outline style
- Ghost: No background
- Danger: Red for delete actions

### Form Elements
- Text inputs with floating labels
- Dropdown selectors
- Checkboxes/Radio buttons
- File upload zone

### Cards
- Basic card with shadow
- Stats card with icon + number
- Feature card with icon + description

### Navigation
- Sidebar items with icons
- Breadcrumb
- Language toggle

### Data Display
- Tables with sorting/filtering
- Charts (bar, line, pie)
- Badges (status indicators)
- Tooltips

### Modals
- Confirmation dialogs
- Info modals
- Form modals
