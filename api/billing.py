import json
from auth import require_auth
from utils import get_db_connection, send_json_response, get_request_body
from config import DB_PATH

@require_auth
def handle_request(handler, method, path):
    parts = path.strip('/').split('/')
    invoice_id = parts[2] if len(parts) > 2 else None

    if method == 'GET':
        if invoice_id:
            return get_invoice(handler, invoice_id)
        else:
            return get_invoices(handler)
    elif method == 'POST':
        return create_invoice(handler)
    elif method == 'PUT':
        if invoice_id:
            return update_invoice(handler, invoice_id)
            
    return send_json_response(handler, 405, {"success": False, "message": "Method not allowed"})

def get_invoices(handler):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT i.*, p.full_name as patient_name 
        FROM invoices i
        LEFT JOIN patients p ON i.patient_id = p.id
        ORDER BY i.invoice_date DESC
    ''')
    invoices = cursor.fetchall()
    conn.close()
    return send_json_response(handler, 200, {"success": True, "data": invoices})

def get_invoice(handler, invoice_id):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
    invoice = cursor.fetchone()
    conn.close()
    if invoice:
        return send_json_response(handler, 200, {"success": True, "data": invoice})
    return send_json_response(handler, 404, {"success": False, "message": "Invoice not found"})

def create_invoice(handler):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT count(*) as count FROM invoices")
    count = cursor.fetchone()['count']
    new_invoice_id = f"INV-{str(count + 1).zfill(5)}"
    
    c_charge = float(data.get('consultation_charge') or 0)
    r_charge = float(data.get('room_charge') or 0)
    l_charge = float(data.get('laboratory_charge') or 0)
    p_charge = float(data.get('pharmacy_charge') or 0)
    o_charge = float(data.get('other_charges') or 0)
    discount = float(data.get('discount') or 0)
    tax_percent = float(data.get('tax') or 0)
    
    subtotal = c_charge + r_charge + l_charge + p_charge + o_charge
    tax_amount = subtotal * (tax_percent / 100)
    total_amount = subtotal + tax_amount - discount
    
    try:
        cursor.execute('''
            INSERT INTO invoices (
                invoice_id, patient_id, invoice_date, consultation_charge, room_charge,
                laboratory_charge, pharmacy_charge, other_charges, discount, tax, total_amount, payment_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            new_invoice_id, data.get('patient_id'), data.get('invoice_date'),
            c_charge, r_charge, l_charge, p_charge, o_charge, discount, tax_percent, total_amount,
            data.get('payment_status', 'Pending')
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 201, {"success": True, "message": "Invoice created"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})

def update_invoice(handler, invoice_id):
    data = get_request_body(handler)
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    c_charge = float(data.get('consultation_charge') or 0)
    r_charge = float(data.get('room_charge') or 0)
    l_charge = float(data.get('laboratory_charge') or 0)
    p_charge = float(data.get('pharmacy_charge') or 0)
    o_charge = float(data.get('other_charges') or 0)
    discount = float(data.get('discount') or 0)
    tax_percent = float(data.get('tax') or 0)
    
    subtotal = c_charge + r_charge + l_charge + p_charge + o_charge
    tax_amount = subtotal * (tax_percent / 100)
    total_amount = subtotal + tax_amount - discount
    
    try:
        cursor.execute('''
            UPDATE invoices SET 
                patient_id=?, invoice_date=?, consultation_charge=?, room_charge=?,
                laboratory_charge=?, pharmacy_charge=?, other_charges=?, discount=?, 
                tax=?, total_amount=?, payment_status=?
            WHERE id=?
        ''', (
            data.get('patient_id'), data.get('invoice_date'),
            c_charge, r_charge, l_charge, p_charge, o_charge, discount, tax_percent, total_amount,
            data.get('payment_status'), invoice_id
        ))
        conn.commit()
        conn.close()
        return send_json_response(handler, 200, {"success": True, "message": "Invoice updated"})
    except Exception as e:
        conn.close()
        return send_json_response(handler, 500, {"success": False, "message": str(e)})
