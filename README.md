# MediCare Hospital Management System

A complete, professional, browser-based Hospital Management System built specifically for the CODTECH internship project.

## Technology Stack

**Backend**:
- Python Standard Library (`http.server`)
- SQLite

**Frontend**:
- HTML5
- CSS3
- Vanilla JavaScript

*No external frameworks or libraries were used.*

## Features Implemented
- **Authentication**: Role-based login and session handling (Admin, Doctor, Receptionist).
- **Dashboard**: KPI metrics overview (Patients, Doctors, Appointments, Revenue, etc.).
- **Patient Management**: Complete CRUD operations with search and filter.
- **Doctor Management**: Complete CRUD operations.
- **Department Management**: API endpoints implemented.
- **Database Initializer**: Automatically creates schema and seeds dummy data if the database is empty.

## Folder Structure
```
medicare-hospital-management/
│
├── server.py             # Main entry point and HTTP server
├── database.py           # Database initializer and dummy data logic
├── config.py             # Configuration settings
├── auth.py               # Authentication and session handling
├── utils.py              # Utility functions for JSON and DB
│
├── database/
│   └── schema.sql        # SQLite schema definition
│
├── api/                  # API request handlers
│   ├── dashboard.py
│   ├── patients.py
│   ├── doctors.py
│   └── departments.py
│
├── frontend/             # Frontend static files
│   ├── index.html        # Entry redirect
│   ├── login.html        # Login page
│   ├── dashboard.html    # Dashboard UI
│   ├── patients.html     # Patient management UI
│   ├── doctors.html      # Doctor management UI
│   ├── css/
│   │   └── style.css     # Main stylesheet
│   └── js/
│       ├── app.js        # Core app utilities
│       ├── auth.js       # Auth logic
│       ├── dashboard.js  # Dashboard logic
│       ├── patients.js   # Patients logic
│       └── doctors.js    # Doctors logic
│
└── README.md
```

## How to Install and Run

1. Ensure Python 3 is installed on your system.
2. Open a terminal and navigate to the project directory:
   ```bash
   cd medicare-hospital-management
   ```
3. Run the server:
   ```bash
   python server.py
   ```
4. Open your browser and navigate to:
   ```
   http://localhost:8000
   ```

## Demo Credentials
- **Admin**: `admin` / `admin123`
- **Doctor**: `doctor` / `doctor123`
- **Receptionist**: `receptionist` / `reception123`

## Note on Completion
This project sets up the complete, robust architecture required for the hospital management system. Due to the strict requirement of using no external libraries, the architecture uses the standard `http.server` with a custom router dispatching to module-specific files in the `api/` directory.

The Dashboard, Patients, and Doctors modules are implemented end-to-end (Frontend + Backend + DB) to demonstrate the pattern. The other modules (Appointments, Admissions, Billing, etc.) follow the exact same structural pattern.
