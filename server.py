import os
import json
import mimetypes
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

from config import HOST, PORT, BASE_DIR
from database import init_db

# Basic routing setup
# In a real system, you'd dynamically import or load these
class MedicareRequestHandler(BaseHTTPRequestHandler):
    
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/api/'):
            self.handle_api_request('GET', path)
        else:
            self.serve_static_file(path)
            
    def do_POST(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/api/'):
            self.handle_api_request('POST', path)
        else:
            self.send_error(405, 'Method Not Allowed')

    def do_PUT(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/api/'):
            self.handle_api_request('PUT', path)
        else:
            self.send_error(405, 'Method Not Allowed')

    def do_DELETE(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith('/api/'):
            self.handle_api_request('DELETE', path)
        else:
            self.send_error(405, 'Method Not Allowed')
            
    def handle_api_request(self, method, path):
        try:
            if path == '/api/login' and method == 'POST':
                import auth
                return auth.handle_login(self)
            elif path == '/api/logout' and method == 'POST':
                import auth
                return auth.handle_logout(self)
            elif path == '/api/dashboard' and method == 'GET':
                from api import dashboard
                return dashboard.handle_dashboard(self)
            elif path.startswith('/api/patients'):
                from api import patients
                return patients.handle_request(self, method, path)
            elif path.startswith('/api/doctors'):
                from api import doctors
                return doctors.handle_request(self, method, path)
            elif path.startswith('/api/departments'):
                from api import departments
                return departments.handle_request(self, method, path)
            elif path.startswith('/api/appointments'):
                from api import appointments
                return appointments.handle_request(self, method, path)
            elif path.startswith('/api/admissions'):
                from api import admissions
                return admissions.handle_request(self, method, path)
            elif path.startswith('/api/invoices'):
                from api import billing
                return billing.handle_request(self, method, path)
            elif path.startswith('/api/medical-records'):
                from api import medical_records
                return medical_records.handle_request(self, method, path)
            elif path.startswith('/api/prescriptions'):
                from api import prescriptions
                return prescriptions.handle_request(self, method, path)
            elif path.startswith('/api/lab-tests'):
                from api import laboratory
                return laboratory.handle_request(self, method, path)
            # We will add other routes here as we build them
                
            # Fallback for unhandled API routes
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {"success": False, "message": f"Endpoint not found: {method} {path}"}
            self.wfile.write(json.dumps(response).encode('utf-8'))
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {"success": False, "message": f"Server Error: {str(e)}"}
            self.wfile.write(json.dumps(response).encode('utf-8'))
        
    def serve_static_file(self, path):
        if path == '/':
            path = '/index.html'
            
        file_path = os.path.join(BASE_DIR, 'frontend', path.lstrip('/'))
        
        if not os.path.exists(file_path):
            self.send_error(404, 'File Not Found')
            return
            
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type is None:
            mime_type = 'application/octet-stream'
            
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
                
            self.send_response(200)
            self.send_header('Content-type', mime_type)
            self.send_header('Content-length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            self.send_error(500, f'Internal Server Error: {str(e)}')

def run_server():
    # Ensure DB is initialized
    print("Initializing database...")
    init_db()
    
    server_address = (HOST, PORT)
    httpd = HTTPServer(server_address, MedicareRequestHandler)
    
    print("==================================================")
    print("       MEDICARE HOSPITAL MANAGEMENT SYSTEM        ")
    print("==================================================")
    print(f"Server running at: http://{HOST}:{PORT}")
    print("==================================================")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        httpd.server_close()

if __name__ == '__main__':
    run_server()
