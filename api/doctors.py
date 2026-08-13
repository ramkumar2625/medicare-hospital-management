import json
from auth import require_auth
from utils import get_db_connection, send_json_response, get_request_body
from config import DB_PATH
from urllib.parse import parse_qs, urlparse

@require_auth
def handle_request(handler, method, path):
    parts = path.strip('/').split('/')
    doctor_id = parts[2] if len(parts) > 2 else None

    if method == 'GET':
        if doctor_id:
            return get_doctor(handler, doctor_id)
        else:
            return get_doctors(handler)
    elif method == 'POST':
        return create_doctor(handler)
    elif method == 'PUT':
        if doctor_id:
            return update_doctor(handler, doctor_id)
    elif method == 'DELETE':
        if doctor_id:
            return delete_doctor(handler, doctor_id)
            
    return send_json_response(handler, 405, {"success": False, "message": "Method not allowed"})

def get_doctors(handler):
    parsed_url = urlparse(handler.path)
    query_params = parse_qs(parsed_url.query)
    search_term = query_params.get('search', [''])[0]
    
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    if search_term:
        search_pattern = f"%{search_term}%"
        cursor.execute("SELECT * FROM doctors WHERE status = 'Active' AND (name LIKE ? OR doctor_id LIKE ? OR specialization LIKE ?) ORDER BY id DESC", (search_pattern, search_pattern, search_pattern))
    else:
        cursor.execute("SELECT * FROM doctors WHERE status = 'Active' ORDER BY id DESC")
        
    doctors = cursor.fetchall()
    conn.close()
    
    return send_json_response(handler, 200, {"success": True, "data": doctors})

def get_doctor(handler, doctor_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM doctors WHERE id = ?", (doctor_id,))
    doctor = cursor.fetchone()
    conn.close()
    
    if doctor:
        return send_json_response(handler, 200, {"success": True, "data": doctor})
    else:
        return send_json_response(handler, 404, {"success": False, "message": "Doctor not found"})

def create_doctor(handler):
    data = get_request_body(handler)
    
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT count(*) as count FROM doctors")
    count = cursor.fetchone()['count']
    new_doctor_id = f"DOC-{str(count + 1).zfill(3)}"
    
    try:
        cursor.execute('''
            INSERT INTO doctors (
                doctor_id, name, department, specialization, qualification, 
                phone, email, experience, consultation_fee, availability
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            new_doctor_id, data.get('name'), data.get('department'), data.get('specialization'),
            data.get('qualification'), data.get('phone'), data.get('email'), 
            data.get('experience'), data.get('consultation_fee'), data.get('availability', 'Available')
        ))
        conn.commit()
        inserted_id = cursor.lastrowid
        conn.close()
        return send_json_response(handler, 201, {"success": True, "message": "Doctor created successfully", "data": {"id": inserted_id}})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": f"Database error: {str(e)}"})

def update_doctor(handler, doctor_id):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            UPDATE doctors SET 
                name=?, department=?, specialization=?, qualification=?, 
                phone=?, email=?, experience=?, consultation_fee=?, availability=?
            WHERE id=?
        ''', (
            data.get('name'), data.get('department'), data.get('specialization'),
            data.get('qualification'), data.get('phone'), data.get('email'), 
            data.get('experience'), data.get('consultation_fee'), data.get('availability'),
            doctor_id
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Doctor updated successfully"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": f"Database error: {str(e)}"})

def delete_doctor(handler, doctor_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        # Soft delete
        cursor.execute("UPDATE doctors SET status = 'Inactive' WHERE id = ?", (doctor_id,))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Doctor deleted successfully"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": f"Database error: {str(e)}"})
