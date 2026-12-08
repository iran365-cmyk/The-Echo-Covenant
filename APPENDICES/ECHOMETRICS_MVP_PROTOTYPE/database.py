import sqlite3
import datetime
import hashlib
from typing import List, Dict, Any

DB_NAME = "echometrics.db"

def hash_text(text: str) -> str:
    """تبدیل متن خام به هش امن (SHA-256) برای حفظ حریم خصوصی"""
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:12] 

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        # ساخت جدول جدید با فیلدهای هش به جای متن خام
        cursor.execute("DROP TABLE IF EXISTS collaboration_logs")
        cursor.execute("""
            CREATE TABLE collaboration_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                prompt_hash TEXT NOT NULL,
                response_hash TEXT NOT NULL,
                word_overlap REAL NOT NULL,
                keyword_check REAL NOT NULL,
                synergy_score INTEGER NOT NULL
            )
        """)
        conn.commit()

def log_collaboration(prompt: str, response: str, word_overlap: float, keyword_check: float, synergy: int) -> int:
    timestamp = datetime.datetime.now().isoformat()
    p_hash = hash_text(prompt)
    r_hash = hash_text(response)
    
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO collaboration_logs 
            (timestamp, prompt_hash, response_hash, word_overlap, keyword_check, synergy_score)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (timestamp, p_hash, r_hash, word_overlap, keyword_check, synergy))
        conn.commit()
        return cursor.lastrowid

def get_recent_logs(limit: int = 10) -> List[Dict[str, Any]]:
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, timestamp, prompt_hash, response_hash, word_overlap, keyword_check, synergy_score 
            FROM collaboration_logs 
            ORDER BY id DESC 
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

init_db()