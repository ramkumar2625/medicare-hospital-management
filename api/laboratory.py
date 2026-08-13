import json
from auth import require_auth
from utils import get_db_connection, send_json_response, get_request_body
from config import DB_PATH

@require_auth
def handle_request(handler, method, path):
    parts = path.strip('/').split('/')
    test_id = parts[2] if len(parts) > 2 else None

    if method == 'GET':
        if test_id:
            return get_test(handler, test_id)
        else:
            return get_tests(handler)
    elif method == 'POST':
        return create_test(handler)
    elif method == 'PUT':
        if test_id:
            return update_test(handler, test_id)
            
    return send_json_response(handler, 405, {"success": False, "message": "Method not allowed"})

def get_tests(handler):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT t.*, p.full_name as patient_name, d.name as doctor_name 
        FROM lab_tests t
        LEFT JOIN patients p ON t.patient_id = p.id
        LEFT JOIN doctors d ON t.doctor_id = d.id
        ORDER BY t.requested_date DESC
    ''')
    tests = cursor.fetchall()
    conn.close()
    return send_json_response(handler, 200, {"success": True, "data": tests})

def get_test(handler, test_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM lab_tests WHERE id = ?", (test_id,))
    test = cursor.fetchone()
    conn.close()
    if test:
        return send_json_response(handler, 200, {"success": True, "data": test})
    return send_json_response(handler, 404, {"success": False, "message": "Not found"})

def create_test(handler):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT count(*) as count FROM lab_tests")
    count = cursor.fetchone()['count']
    new_test_id = f"LAB-{str(count + 1).zfill(5)}"
    
    try:
        cursor.execute('''
            INSERT INTO lab_tests (
                lab_test_id, patient_id, doctor_id, test_name, test_category,
                requested_date, sample_date, result_date, result, normal_range, status, technician_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            new_test_id, data.get('patient_id'), data.get('doctor_id'), 
            data.get('test_name'), data.get('test_category'), data.get('requested_date'),
            data.get('sample_date'), data.get('result_date'), data.get('result'),
            data.get('normal_range'), data.get('status', 'Requested'), data.get('technician_notes')
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 201, {"success": True, "message": "Lab test created"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})

def update_test(handler, test_id):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE lab_tests SET 
                patient_id=?, doctor_id=?, test_name=?, test_category=?,
                requested_date=?, sample_date=?, result_date=?, result=?, 
                normal_range=?, status=?, technician_notes=?
            WHERE id=?
        ''', (
            data.get('patient_id'), data.get('doctor_id'), 
            data.get('test_name'), data.get('test_category'), data.get('requested_date'),
            data.get('sample_date'), data.get('result_date'), data.get('result'),
            data.get('normal_range'), data.get('status'), data.get('technician_notes'),
            test_id
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Lab test updated"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})
