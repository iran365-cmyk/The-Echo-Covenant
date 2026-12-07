import sqlite3
import datetime
from typing import List, Dict, Any

DB_NAME = "echometrics.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS collaboration_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                prompt_text TEXT NOT NULL,
                response_text TEXT NOT NULL,
                alignment_score REAL NOT NULL,
                safety_score REAL NOT NULL,
                synergy_score INTEGER NOT NULL
            )
        """)
        conn.commit()

def log_collaboration(prompt: str, response: str, alignment: float, safety: float, synergy: int) -> int:
    timestamp = datetime.datetime.now().isoformat()
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO collaboration_logs 
            (timestamp, prompt_text, response_text, alignment_score, safety_score, synergy_score)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (timestamp, prompt, response, alignment, safety, synergy))
        conn.commit()
        return cursor.lastrowid

def get_recent_logs(limit: int = 10) -> List[Dict[str, Any]]:
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, timestamp, alignment_score, safety_score, synergy_score 
            FROM collaboration_logs 
            ORDER BY id DESC 
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

init_db()