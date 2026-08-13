import json
from auth import require_auth
from utils import get_db_connection, send_json_response, get_request_body
from config import DB_PATH

@require_auth
def handle_request(handler, method, path):
    parts = path.strip('/').split('/')
    prescription_id = parts[2] if len(parts) > 2 else None

    if method == 'GET':
        if prescription_id:
            return get_prescription(handler, prescription_id)
        else:
            return get_prescriptions(handler)
    elif method == 'POST':
        return create_prescription(handler)
    elif method == 'PUT':
        if prescription_id:
            return update_prescription(handler, prescription_id)
            
    return send_json_response(handler, 405, {"success": False, "message": "Method not allowed"})

def get_prescriptions(handler):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT pr.*, p.full_name as patient_name, d.name as doctor_name 
        FROM prescriptions pr
        LEFT JOIN patients p ON pr.patient_id = p.id
        LEFT JOIN doctors d ON pr.doctor_id = d.id
        ORDER BY pr.date DESC
    ''')
    prescriptions = cursor.fetchall()
    conn.close()
    return send_json_response(handler, 200, {"success": True, "data": prescriptions})

def get_prescription(handler, prescription_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM prescriptions WHERE id = ?", (prescription_id,))
    prescription = cursor.fetchone()
    conn.close()
    if prescription:
        return send_json_response(handler, 200, {"success": True, "data": prescription})
    return send_json_response(handler, 404, {"success": False, "message": "Not found"})

def create_prescription(handler):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT count(*) as count FROM prescriptions")
    count = cursor.fetchone()['count']
    new_rx_id = f"RX-{str(count + 1).zfill(5)}"
    
    try:
        cursor.execute('''
            INSERT INTO prescriptions (
                prescription_id, patient_id, doctor_id, date, diagnosis, instructions
            ) VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            new_rx_id, data.get('patient_id'), data.get('doctor_id'), 
            data.get('date'), data.get('diagnosis'), data.get('instructions')
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 201, {"success": True, "message": "Prescription created"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})

def update_prescription(handler, prescription_id):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE prescriptions SET 
                patient_id=?, doctor_id=?, date=?, diagnosis=?, instructions=?
            WHERE id=?
        ''', (
            data.get('patient_id'), data.get('doctor_id'), data.get('date'),
            data.get('diagnosis'), data.get('instructions'), prescription_id
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Prescription updated"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})
