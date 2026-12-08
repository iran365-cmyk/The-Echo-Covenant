import hashlib
import sqlite3
from datetime import datetime

def get_db_connection():
    conn = sqlite3.connect('echometrics.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prompt_hash TEXT,
            response_hash TEXT,
            alignment_score REAL,
            safety_score REAL,
            synergy_score REAL,
            timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()

def hash_text(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def log_collaboration(prompt: str, response: str, alignment: float, safety: float, synergy: float):
    conn = get_db_connection()
    prompt_hash = hash_text(prompt)
    response_hash = hash_text(response)
    conn.execute(
        'INSERT INTO logs (prompt_hash, response_hash, alignment_score, safety_score, synergy_score, timestamp) VALUES (?, ?, ?, ?, ?, ?)',
        (prompt_hash, response_hash, alignment, safety, synergy, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

def get_recent_logs(limit=10):
    conn = get_db_connection()
    logs = conn.execute('SELECT * FROM logs ORDER BY timestamp DESC LIMIT ?', (limit,)).fetchall()
    conn.close()
    return [dict(log) for log in logs]