import pymysql
from dotenv import load_dotenv
import os

load_dotenv()

# Parse database URL to get connection details
db_url = os.environ.get(
    'DATABASE_URL', 'mysql+pymysql://root:#R20050901r#@localhost/devmate_db')
# Extract credentials from URL: mysql+pymysql://user:password@host/db
url_parts = db_url.replace('mysql+pymysql://', '').split('@')
credentials = url_parts[0].split(':')
host_db = url_parts[1].split('/')

username = credentials[0]
password = credentials[1] if len(credentials) > 1 else ''
host = host_db[0]
database = host_db[1]

print(f"Creating database '{database}' on {host}...")

try:
    # Connect to MySQL without specifying database
    connection = pymysql.connect(
        host=host,
        user=username,
        password=password,
        charset='utf8mb4'
    )

    cursor = connection.cursor()

    # Create database with UTF8
    cursor.execute(
        f"CREATE DATABASE IF NOT EXISTS `{database}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")

    print(f"✅ Database '{database}' created successfully!")

    cursor.close()
    connection.close()

except Exception as e:
    print(f"❌ Error: {e}")
