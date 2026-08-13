CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    dob DATE,
    gender TEXT,
    blood_group TEXT,
    phone TEXT,
    email TEXT,
    address TEXT,
    emergency_contact TEXT,
    emergency_phone TEXT,
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    insurance_number TEXT,
    status TEXT DEFAULT 'Active'
);

CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    department_name TEXT NOT NULL,
    description TEXT,
    head_doctor TEXT,
    location TEXT,
    contact_number TEXT,
    status TEXT DEFAULT 'Active'
);

CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor_id TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    department TEXT NOT NULL,
    specialization TEXT,
    qualification TEXT,
    phone TEXT,
    email TEXT,
    experience INTEGER,
    consultation_fee REAL,
    availability TEXT DEFAULT 'Available',
    status TEXT DEFAULT 'Active'
);

CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    doctor_id INTEGER,
    department TEXT,
    appointment_date DATE,
    appointment_time TEXT,
    reason TEXT,
    status TEXT DEFAULT 'Scheduled',
    notes TEXT,
    FOREIGN KEY(patient_id) REFERENCES patients(id),
    FOREIGN KEY(doctor_id) REFERENCES doctors(id)
);

CREATE TABLE IF NOT EXISTS rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number TEXT UNIQUE NOT NULL,
    room_type TEXT,
    floor TEXT,
    daily_charge REAL,
    status TEXT DEFAULT 'Available'
);

CREATE TABLE IF NOT EXISTS admissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    admission_id TEXT UNIQUE NOT NULL,
    patient_id INTEGER,
    doctor_id INTEGER,
    room_id INTEGER,
    admission_date DATE,
    expected_discharge_date DATE,
    actual_discharge_date DATE,
    diagnosis TEXT,
    status TEXT DEFAULT 'Admitted',
    FOREIGN KEY(patient_id) REFERENCES patients(id),
    FOREIGN KEY(doctor_id) REFERENCES doctors(id),
    FOREIGN KEY(room_id) REFERENCES rooms(id)
);

CREATE TABLE IF NOT EXISTS medical_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    doctor_id INTEGER,
    visit_date DATE,
    symptoms TEXT,
    diagnosis TEXT,
    treatment TEXT,
    notes TEXT,
    follow_up_date DATE,
    FOREIGN KEY(patient_id) REFERENCES patients(id),
    FOREIGN KEY(doctor_id) REFERENCES doctors(id)
);

CREATE TABLE IF NOT EXISTS prescriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prescription_id TEXT UNIQUE NOT NULL,
    patient_id INTEGER,
    doctor_id INTEGER,
    date DATE,
    diagnosis TEXT,
    instructions TEXT,
    FOREIGN KEY(patient_id) REFERENCES patients(id),
    FOREIGN KEY(doctor_id) REFERENCES doctors(id)
);

CREATE TABLE IF NOT EXISTS prescription_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prescription_id INTEGER,
    medicine_name TEXT,
    dosage TEXT,
    frequency TEXT,
    duration TEXT,
    route TEXT,
    instructions TEXT,
    FOREIGN KEY(prescription_id) REFERENCES prescriptions(id)
);

CREATE TABLE IF NOT EXISTS lab_tests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lab_test_id TEXT UNIQUE NOT NULL,
    patient_id INTEGER,
    doctor_id INTEGER,
    test_name TEXT,
    test_category TEXT,
    requested_date DATE,
    sample_date DATE,
    result_date DATE,
    result TEXT,
    normal_range TEXT,
    status TEXT DEFAULT 'Requested',
    technician_notes TEXT,
    FOREIGN KEY(patient_id) REFERENCES patients(id),
    FOREIGN KEY(doctor_id) REFERENCES doctors(id)
);

CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id TEXT UNIQUE NOT NULL,
    patient_id INTEGER,
    invoice_date DATE,
    consultation_charge REAL DEFAULT 0,
    room_charge REAL DEFAULT 0,
    laboratory_charge REAL DEFAULT 0,
    pharmacy_charge REAL DEFAULT 0,
    other_charges REAL DEFAULT 0,
    discount REAL DEFAULT 0,
    tax REAL DEFAULT 0,
    total_amount REAL DEFAULT 0,
    payment_status TEXT DEFAULT 'Pending',
    FOREIGN KEY(patient_id) REFERENCES patients(id)
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    payment_id TEXT UNIQUE NOT NULL,
    invoice_id INTEGER,
    patient_id INTEGER,
    payment_date DATE,
    amount REAL,
    payment_method TEXT,
    transaction_reference TEXT,
    notes TEXT,
    FOREIGN KEY(invoice_id) REFERENCES invoices(id),
    FOREIGN KEY(patient_id) REFERENCES patients(id)
);
