import sqlite3
import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DB_PATH = os.path.join(BASE_DIR, "data", "interviews.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS completed_interviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT UNIQUE NOT NULL,
            domain TEXT NOT NULL,
            completion_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            final_report JSON NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def save_interview_report(session_id, domain, final_report):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO completed_interviews (session_id, domain, final_report)
        VALUES (?, ?, ?)
    ''', (session_id, domain, json.dumps(final_report)))
    conn.commit()
    conn.close()

# Initialize DB when this module loads
init_db()
