import json
from auth import require_auth
from utils import get_db_connection, send_json_response, get_request_body
from config import DB_PATH
from urllib.parse import parse_qs, urlparse

@require_auth
def handle_request(handler, method, path):
    parts = path.strip('/').split('/')
    appointment_id = parts[2] if len(parts) > 2 else None

    if method == 'GET':
        if appointment_id:
            return get_appointment(handler, appointment_id)
        else:
            return get_appointments(handler)
    elif method == 'POST':
        return create_appointment(handler)
    elif method == 'PUT':
        if appointment_id:
            return update_appointment(handler, appointment_id)
    elif method == 'DELETE':
        if appointment_id:
            return delete_appointment(handler, appointment_id)
            
    return send_json_response(handler, 405, {"success": False, "message": "Method not allowed"})

def get_appointments(handler):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT a.*, p.full_name as patient_name, d.name as doctor_name 
        FROM appointments a
        LEFT JOIN patients p ON a.patient_id = p.id
        LEFT JOIN doctors d ON a.doctor_id = d.id
        ORDER BY a.appointment_date DESC, a.appointment_time DESC
    ''')
    appointments = cursor.fetchall()
    conn.close()
    return send_json_response(handler, 200, {"success": True, "data": appointments})

def get_appointment(handler, appointment_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM appointments WHERE id = ?", (appointment_id,))
    appointment = cursor.fetchone()
    conn.close()
    if appointment:
        return send_json_response(handler, 200, {"success": True, "data": appointment})
    return send_json_response(handler, 404, {"success": False, "message": "Appointment not found"})

def create_appointment(handler):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO appointments (
                patient_id, doctor_id, department, appointment_date, appointment_time, reason, notes, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('patient_id'), data.get('doctor_id'), data.get('department'),
            data.get('appointment_date'), data.get('appointment_time'), data.get('reason'),
            data.get('notes'), data.get('status', 'Scheduled')
        ))
        conn.commit()
        inserted_id = cursor.lastrowid
        conn.close()
        return send_json_response(handler, 201, {"success": True, "message": "Appointment created"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})

def update_appointment(handler, appointment_id):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE appointments SET 
                patient_id=?, doctor_id=?, department=?, appointment_date=?, 
                appointment_time=?, reason=?, notes=?, status=?
            WHERE id=?
        ''', (
            data.get('patient_id'), data.get('doctor_id'), data.get('department'),
            data.get('appointment_date'), data.get('appointment_time'), data.get('reason'),
            data.get('notes'), data.get('status'), appointment_id
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Appointment updated"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})

def delete_appointment(handler, appointment_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Appointment deleted"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})
