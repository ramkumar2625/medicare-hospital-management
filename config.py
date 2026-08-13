import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database', 'hospital.db')
SCHEMA_PATH = os.path.join(BASE_DIR, 'database', 'schema.sql')

# Server settings
PORT = 8000
HOST = 'localhost'

# Security
SECRET_KEY = 'super_secret_internship_key'
