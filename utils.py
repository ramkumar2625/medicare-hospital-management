import json
import sqlite3
from urllib.parse import parse_qs, urlparse

def send_json_response(handler, status_code, data):
    handler.send_response(status_code)
    handler.send_header('Content-type', 'application/json')
    handler.end_headers()
    handler.wfile.write(json.dumps(data).encode('utf-8'))

def get_request_body(handler):
    content_length = int(handler.headers.get('Content-Length', 0))
    if content_length > 0:
        post_data = handler.rfile.read(content_length)
        return json.loads(post_data.decode('utf-8'))
    return {}

def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

def get_db_connection(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = dict_factory
    return conn
