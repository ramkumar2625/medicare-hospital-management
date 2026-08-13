import json
from auth import require_auth
from utils import get_db_connection, send_json_response, get_request_body
from config import DB_PATH
from urllib.parse import parse_qs, urlparse

@require_auth
def handle_request(handler, method, path):
    parts = path.strip('/').split('/')
    patient_id = parts[2] if len(parts) > 2 else None

    if method == 'GET':
        if patient_id:
            return get_patient(handler, patient_id)
        else:
            return get_patients(handler)
    elif method == 'POST':
        return create_patient(handler)
    elif method == 'PUT':
        if patient_id:
            return update_patient(handler, patient_id)
    elif method == 'DELETE':
        if patient_id:
            return delete_patient(handler, patient_id)
            
    return send_json_response(handler, 405, {"success": False, "message": "Method not allowed"})

def get_patients(handler):
    parsed_url = urlparse(handler.path)
    query_params = parse_qs(parsed_url.query)
    search_term = query_params.get('search', [''])[0]
    
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    if search_term:
        search_pattern = f"%{search_term}%"
        cursor.execute("SELECT * FROM patients WHERE status = 'Active' AND (full_name LIKE ? OR patient_id LIKE ? OR phone LIKE ?) ORDER BY id DESC", (search_pattern, search_pattern, search_pattern))
    else:
        cursor.execute("SELECT * FROM patients WHERE status = 'Active' ORDER BY id DESC")
        
    patients = cursor.fetchall()
    conn.close()
    
    return send_json_response(handler, 200, {"success": True, "data": patients})

def get_patient(handler, patient_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
    patient = cursor.fetchone()
    conn.close()
    
    if patient:
        return send_json_response(handler, 200, {"success": True, "data": patient})
    else:
        return send_json_response(handler, 404, {"success": False, "message": "Patient not found"})

def create_patient(handler):
    data = get_request_body(handler)
    
    # Generate unique patient ID
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT count(*) as count FROM patients")
    count = cursor.fetchone()['count']
    new_patient_id = f"PAT-{str(count + 1).zfill(5)}"
    
    try:
        cursor.execute('''
            INSERT INTO patients (
                patient_id, full_name, dob, gender, blood_group, 
                phone, email, address, emergency_contact, emergency_phone, insurance_number
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            new_patient_id, data.get('full_name'), data.get('dob'), data.get('gender'),
            data.get('blood_group'), data.get('phone'), data.get('email'), data.get('address'),
            data.get('emergency_contact'), data.get('emergency_phone'), data.get('insurance_number')
        ))
        conn.commit()
        inserted_id = cursor.lastrowid
        conn.close()
        return send_json_response(handler, 201, {"success": True, "message": "Patient created successfully", "data": {"id": inserted_id}})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": f"Database error: {str(e)}"})

def update_patient(handler, patient_id):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            UPDATE patients SET 
                full_name=?, dob=?, gender=?, blood_group=?, 
                phone=?, email=?, address=?, emergency_contact=?, 
                emergency_phone=?, insurance_number=?
            WHERE id=?
        ''', (
            data.get('full_name'), data.get('dob'), data.get('gender'),
            data.get('blood_group'), data.get('phone'), data.get('email'), data.get('address'),
            data.get('emergency_contact'), data.get('emergency_phone'), data.get('insurance_number'),
            patient_id
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Patient updated successfully"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": f"Database error: {str(e)}"})

def delete_patient(handler, patient_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        # Soft delete
        cursor.execute("UPDATE patients SET status = 'Inactive' WHERE id = ?", (patient_id,))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Patient deleted successfully"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": f"Database error: {str(e)}"})
