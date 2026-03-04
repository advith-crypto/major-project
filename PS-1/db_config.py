"""
db_config.py — MySQL connection configuration.
Update the values below to match your MySQL Workbench credentials.
"""

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "Satya1234@",
    "database": "agrisense",
    "auth_plugin": "mysql_native_password",   # Fix for MySQL 8+ on Windows
}
