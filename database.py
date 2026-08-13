import sqlite3
import hashlib
import os
from config import DB_PATH, SCHEMA_PATH

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def init_db():
    db_exists = os.path.exists(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    with open(SCHEMA_PATH, 'r') as f:
        cursor.executescript(f.read())
        
    # Check if we need to insert sample data
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    
    if count == 0:
        print("Inserting sample data...")
        # Insert Users
        users = [
            ('admin', hash_password('admin123'), 'Admin'),
            ('doctor', hash_password('doctor123'), 'Doctor'),
            ('receptionist', hash_password('reception123'), 'Receptionist')
        ]
        cursor.executemany("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", users)
        
        # Insert Departments
        departments = [
            ('Cardiology', 'Heart and vascular diseases', 'Dr. Smith', 'Block A, 1st Floor', '1001'),
            ('Neurology', 'Brain and nervous system', 'Dr. Jones', 'Block A, 2nd Floor', '1002'),
            ('Orthopedics', 'Bones and joints', 'Dr. Davis', 'Block B, 1st Floor', '1003'),
            ('Pediatrics', 'Children health', 'Dr. Wilson', 'Block B, 2nd Floor', '1004'),
            ('Emergency', '24/7 Emergency care', 'Dr. Brown', 'Ground Floor', '1000')
        ]
        cursor.executemany("INSERT INTO departments (department_name, description, head_doctor, location, contact_number) VALUES (?, ?, ?, ?, ?)", departments)
        
        # Insert Doctors
        doctors = [
            ('DOC-001', 'Dr. Smith', 'Cardiology', 'Cardiologist', 'MD, DM', '555-0101', 'smith@medicare.com', 15, 1000.0, 'Available'),
            ('DOC-002', 'Dr. Jones', 'Neurology', 'Neurologist', 'MD, DM', '555-0102', 'jones@medicare.com', 12, 1200.0, 'Available'),
            ('DOC-003', 'Dr. Davis', 'Orthopedics', 'Orthopedic Surgeon', 'MS', '555-0103', 'davis@medicare.com', 10, 800.0, 'Available')
        ]
        cursor.executemany("INSERT INTO doctors (doctor_id, name, department, specialization, qualification, phone, email, experience, consultation_fee, availability) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", doctors)
        
        # Insert Patients
        patients = [
            ('PAT-00001', 'John Doe', '1980-05-15', 'Male', 'O+', '555-1001', 'john@example.com', '123 Main St', 'Jane Doe', '555-2001', 'INS-12345'),
            ('PAT-00002', 'Alice Smith', '1992-08-20', 'Female', 'A-', '555-1002', 'alice@example.com', '456 Oak St', 'Bob Smith', '555-2002', 'INS-67890'),
            ('PAT-00003', 'Robert Johnson', '1975-11-10', 'Male', 'B+', '555-1003', 'robert@example.com', '789 Pine St', 'Mary Johnson', '555-2003', 'INS-11223')
        ]
        cursor.executemany("INSERT INTO patients (patient_id, full_name, dob, gender, blood_group, phone, email, address, emergency_contact, emergency_phone, insurance_number) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", patients)
        
        # Insert Rooms
        rooms = [
            ('101', 'General Ward', '1st Floor', 500.0),
            ('102', 'Semi Private', '1st Floor', 1000.0),
            ('201', 'Private', '2nd Floor', 2000.0),
            ('202', 'ICU', '2nd Floor', 5000.0),
            ('001', 'Emergency', 'Ground Floor', 1500.0)
        ]
        cursor.executemany("INSERT INTO rooms (room_number, room_type, floor, daily_charge) VALUES (?, ?, ?, ?)", rooms)

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
