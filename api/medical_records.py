import json
from auth import require_auth
from utils import get_db_connection, send_json_response, get_request_body
from config import DB_PATH

@require_auth
def handle_request(handler, method, path):
    parts = path.strip('/').split('/')
    record_id = parts[2] if len(parts) > 2 else None

    if method == 'GET':
        if record_id:
            return get_record(handler, record_id)
        else:
            return get_records(handler)
    elif method == 'POST':
        return create_record(handler)
    elif method == 'PUT':
        if record_id:
            return update_record(handler, record_id)
            
    return send_json_response(handler, 405, {"success": False, "message": "Method not allowed"})

def get_records(handler):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT m.*, p.full_name as patient_name, d.name as doctor_name 
        FROM medical_records m
        LEFT JOIN patients p ON m.patient_id = p.id
        LEFT JOIN doctors d ON m.doctor_id = d.id
        ORDER BY m.visit_date DESC
    ''')
    records = cursor.fetchall()
    conn.close()
    return send_json_response(handler, 200, {"success": True, "data": records})

def get_record(handler, record_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM medical_records WHERE id = ?", (record_id,))
    record = cursor.fetchone()
    conn.close()
    if record:
        return send_json_response(handler, 200, {"success": True, "data": record})
    return send_json_response(handler, 404, {"success": False, "message": "Not found"})

def create_record(handler):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO medical_records (
                patient_id, doctor_id, visit_date, symptoms, diagnosis, treatment, notes, follow_up_date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data.get('patient_id'), data.get('doctor_id'), data.get('visit_date'),
            data.get('symptoms'), data.get('diagnosis'), data.get('treatment'),
            data.get('notes'), data.get('follow_up_date')
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 201, {"success": True, "message": "Record created"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})

def update_record(handler, record_id):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE medical_records SET 
                patient_id=?, doctor_id=?, visit_date=?, symptoms=?, 
                diagnosis=?, treatment=?, notes=?, follow_up_date=?
            WHERE id=?
        ''', (
            data.get('patient_id'), data.get('doctor_id'), data.get('visit_date'),
            data.get('symptoms'), data.get('diagnosis'), data.get('treatment'),
            data.get('notes'), data.get('follow_up_date'), record_id
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Record updated"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})
