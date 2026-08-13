import json
from auth import require_auth
from utils import get_db_connection, send_json_response, get_request_body
from config import DB_PATH
from urllib.parse import parse_qs, urlparse

@require_auth
def handle_request(handler, method, path):
    parts = path.strip('/').split('/')
    department_id = parts[2] if len(parts) > 2 else None

    if method == 'GET':
        if department_id:
            return get_department(handler, department_id)
        else:
            return get_departments(handler)
    elif method == 'POST':
        return create_department(handler)
    elif method == 'PUT':
        if department_id:
            return update_department(handler, department_id)
    elif method == 'DELETE':
        if department_id:
            return delete_department(handler, department_id)
            
    return send_json_response(handler, 405, {"success": False, "message": "Method not allowed"})

def get_departments(handler):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM departments WHERE status = 'Active'")
    departments = cursor.fetchall()
    conn.close()
    return send_json_response(handler, 200, {"success": True, "data": departments})

def get_department(handler, department_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM departments WHERE id = ?", (department_id,))
    department = cursor.fetchone()
    conn.close()
    if department:
        return send_json_response(handler, 200, {"success": True, "data": department})
    return send_json_response(handler, 404, {"success": False, "message": "Department not found"})

def create_department(handler):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO departments (
                department_name, description, head_doctor, location, contact_number
            ) VALUES (?, ?, ?, ?, ?)
        ''', (
            data.get('department_name'), data.get('description'), data.get('head_doctor'),
            data.get('location'), data.get('contact_number')
        ))
        conn.commit()
        inserted_id = cursor.lastrowid
        conn.close()
        return send_json_response(handler, 201, {"success": True, "message": "Department created", "data": {"id": inserted_id}})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})

def update_department(handler, department_id):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE departments SET 
                department_name=?, description=?, head_doctor=?, location=?, contact_number=?
            WHERE id=?
        ''', (
            data.get('department_name'), data.get('description'), data.get('head_doctor'),
            data.get('location'), data.get('contact_number'), department_id
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Department updated"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})

def delete_department(handler, department_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE departments SET status = 'Inactive' WHERE id = ?", (department_id,))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Department deleted"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})
