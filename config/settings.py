import os

BASE_URL="http://localhost:8080"
USERNAME="admin"
PASSWORD="admin123"

DB_HOST="localhost"
DB_PORT = 3307
DB_USER = "root"
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = "ry-vue"
