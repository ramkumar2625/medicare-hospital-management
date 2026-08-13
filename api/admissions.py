import json
from auth import require_auth
from utils import get_db_connection, send_json_response, get_request_body
from config import DB_PATH

@require_auth
def handle_request(handler, method, path):
    parts = path.strip('/').split('/')
    admission_id = parts[2] if len(parts) > 2 else None

    if method == 'GET':
        if admission_id:
            return get_admission(handler, admission_id)
        else:
            return get_admissions(handler)
    elif method == 'POST':
        return create_admission(handler)
    elif method == 'PUT':
        if admission_id:
            return update_admission(handler, admission_id)
    elif method == 'DELETE':
        if admission_id:
            return delete_admission(handler, admission_id)
            
    return send_json_response(handler, 405, {"success": False, "message": "Method not allowed"})

def get_admissions(handler):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT a.*, p.full_name as patient_name, d.name as doctor_name, r.room_number 
        FROM admissions a
        LEFT JOIN patients p ON a.patient_id = p.id
        LEFT JOIN doctors d ON a.doctor_id = d.id
        LEFT JOIN rooms r ON a.room_id = r.id
        ORDER BY a.admission_date DESC
    ''')
    admissions = cursor.fetchall()
    conn.close()
    return send_json_response(handler, 200, {"success": True, "data": admissions})

def get_admission(handler, admission_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM admissions WHERE id = ?", (admission_id,))
    admission = cursor.fetchone()
    conn.close()
    if admission:
        return send_json_response(handler, 200, {"success": True, "data": admission})
    return send_json_response(handler, 404, {"success": False, "message": "Admission not found"})

def create_admission(handler):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT count(*) as count FROM admissions")
    count = cursor.fetchone()['count']
    new_admission_id = f"ADM-{str(count + 1).zfill(4)}"
    
    try:
        cursor.execute('''
            INSERT INTO admissions (
                admission_id, patient_id, doctor_id, room_id, admission_date, 
                expected_discharge_date, diagnosis, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            new_admission_id, data.get('patient_id'), data.get('doctor_id'), data.get('room_id'),
            data.get('admission_date'), data.get('expected_discharge_date'), data.get('diagnosis'),
            data.get('status', 'Admitted')
        ))
        # Update room status
        if data.get('room_id'):
            cursor.execute("UPDATE rooms SET status = 'Occupied' WHERE id = ?", (data.get('room_id'),))
            
        conn.commit()
        conn.close()
        return send_json_response(handler, 201, {"success": True, "message": "Admission created"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})

def update_admission(handler, admission_id):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        # Get old room id to make it available if changed
        cursor.execute("SELECT room_id, status FROM admissions WHERE id = ?", (admission_id,))
        old_data = cursor.fetchone()
        
        cursor.execute('''
            UPDATE admissions SET 
                patient_id=?, doctor_id=?, room_id=?, admission_date=?, 
                expected_discharge_date=?, actual_discharge_date=?, diagnosis=?, status=?
            WHERE id=?
        ''', (
            data.get('patient_id'), data.get('doctor_id'), data.get('room_id'),
            data.get('admission_date'), data.get('expected_discharge_date'), 
            data.get('actual_discharge_date'), data.get('diagnosis'), data.get('status'),
            admission_id
        ))
        
        # Logic for room statuses
        if old_data and old_data['room_id'] != data.get('room_id'):
            if old_data['room_id']:
                cursor.execute("UPDATE rooms SET status = 'Available' WHERE id = ?", (old_data['room_id'],))
            if data.get('room_id'):
                cursor.execute("UPDATE rooms SET status = 'Occupied' WHERE id = ?", (data.get('room_id'),))
                
        if data.get('status') == 'Discharged' and data.get('room_id'):
            cursor.execute("UPDATE rooms SET status = 'Available' WHERE id = ?", (data.get('room_id'),))
            
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Admission updated"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})

def delete_admission(handler, admission_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM admissions WHERE id = ?", (admission_id,))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Admission deleted"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})
