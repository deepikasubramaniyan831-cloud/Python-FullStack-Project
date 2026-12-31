import os
import sqlite3
import mysql.connector
from mysql.connector import Error

DB_NAME = os.getenv('MYSQL_DATABASE', 'mental_health')
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'port': int(os.getenv('MYSQL_PORT', '3306')),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': DB_NAME
}
DB_CONFIG_NO_DB = DB_CONFIG.copy()
DB_CONFIG_NO_DB.pop('database', None)
SQLITE_PATH = os.getenv('SQLITE_PATH', os.path.join(os.path.dirname(__file__), 'mood_logs.db'))


def get_db_provider():
    return os.getenv('DB_PROVIDER', 'sqlite').lower()


def is_sqlite():
    return get_db_provider() == 'sqlite'


def get_connection(use_database=True):
    if is_sqlite():
        conn = sqlite3.connect(SQLITE_PATH, detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)
        conn.row_factory = sqlite3.Row
        return conn

    config = DB_CONFIG if use_database else DB_CONFIG_NO_DB
    return mysql.connector.connect(**config)


def create_database():
    if is_sqlite():
        sqlite_dir = os.path.dirname(SQLITE_PATH)
        if sqlite_dir and not os.path.exists(sqlite_dir):
            os.makedirs(sqlite_dir, exist_ok=True)
        # SQLite creates the file automatically on connect.
        conn = get_connection()
        conn.close()
        return

    conn = get_connection(use_database=False)
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            conn.commit()
    finally:
        conn.close()


def create_tables():
    sql = '''
    CREATE TABLE IF NOT EXISTS mood_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mood_key VARCHAR(32) NOT NULL,
        mood_score INT NOT NULL,
        notes TEXT,
        created_at DATETIME NOT NULL
    );
    '''
    conn = get_connection()
    try:
        cursor = conn.cursor()
        try:
            cursor.execute(sql)
            conn.commit()
        finally:
            cursor.close()
    finally:
        conn.close()
