import json
from auth import require_auth
from utils import get_db_connection, send_json_response
from config import DB_PATH

@require_auth
def handle_dashboard(handler):
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    
    # Total Patients
    cursor.execute("SELECT COUNT(*) as count FROM patients WHERE status = 'Active'")
    total_patients = cursor.fetchone()['count']
    
    # Today's Appointments
    cursor.execute("SELECT COUNT(*) as count FROM appointments WHERE appointment_date = date('now')")
    todays_appointments = cursor.fetchone()['count']
    
    # Available Doctors
    cursor.execute("SELECT COUNT(*) as count FROM doctors WHERE availability = 'Available' AND status = 'Active'")
    available_doctors = cursor.fetchone()['count']
    
    # Active Admissions
    cursor.execute("SELECT COUNT(*) as count FROM admissions WHERE status = 'Admitted'")
    active_admissions = cursor.fetchone()['count']
    
    # Pending Lab Tests
    cursor.execute("SELECT COUNT(*) as count FROM lab_tests WHERE status = 'Requested' OR status = 'Sample Collected'")
    pending_lab_tests = cursor.fetchone()['count']
    
    # Today's Revenue
    cursor.execute("SELECT COALESCE(SUM(amount), 0) as total FROM payments WHERE payment_date = date('now')")
    todays_revenue = cursor.fetchone()['total']
    
    conn.close()
    
    data = {
        "total_patients": total_patients,
        "todays_appointments": todays_appointments,
        "available_doctors": available_doctors,
        "active_admissions": active_admissions,
        "pending_lab_tests": pending_lab_tests,
        "todays_revenue": todays_revenue
    }
    
    return send_json_response(handler, 200, {"success": True, "data": data})
