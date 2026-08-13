import json
import hashlib
import uuid
from utils import get_db_connection, send_json_response, get_request_body
from config import DB_PATH

# Simple in-memory session store for the scope of this project
# Map token -> user_info dict
SESSIONS = {}

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def handle_login(handler):
    body = get_request_body(handler)
    username = body.get('username')
    password = body.get('password')
    
    if not username or not password:
        return send_json_response(handler, 400, {"success": False, "message": "Username and password are required"})
        
    password_hash = hash_password(password)
    
    conn = get_db_connection(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, role FROM users WHERE username = ? AND password_hash = ?", (username, password_hash))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        token = str(uuid.uuid4())
        SESSIONS[token] = user
        return send_json_response(handler, 200, {
            "success": True,
            "message": "Login successful",
            "token": token,
            "user": user
        })
    else:
        return send_json_response(handler, 401, {"success": False, "message": "Invalid username or password"})

def handle_logout(handler):
    token = get_token_from_header(handler)
    if token in SESSIONS:
        del SESSIONS[token]
    return send_json_response(handler, 200, {"success": True, "message": "Logged out successfully"})

def get_token_from_header(handler):
    auth_header = handler.headers.get('Authorization')
    if auth_header and auth_header.startswith('Bearer '):
        return auth_header.split(' ')[1]
    return None

def get_current_user(handler):
    token = get_token_from_header(handler)
    return SESSIONS.get(token)

def require_auth(func):
    def wrapper(handler, *args, **kwargs):
        user = get_current_user(handler)
        if not user:
            return send_json_response(handler, 401, {"success": False, "message": "Unauthorized. Please log in."})
        return func(handler, *args, **kwargs)
    return wrapper
