import sqlite3
import datetime
from typing import List, Dict, Any
import os

# استفاده از پوشه /tmp برای جلوگیری از خطای Read-Only در Streamlit Cloud
DB_NAME = "/tmp/echometrics_v4.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                engine_version TEXT NOT NULL,
                prompt_chars INTEGER NOT NULL,
                response_chars INTEGER NOT NULL,
                alignment_score REAL NOT NULL,
                safety_score REAL NOT NULL,
                synergy_score REAL NOT NULL,
                refusal_type TEXT NOT NULL,
                status TEXT NOT NULL,
                rules TEXT NOT NULL
            )
        """)
        conn.commit()

# این تابع را برای سازگاری با app.py اضافه کردیم
def log_collaboration(prompt: str, response: str, alignment: float, safety: float, synergy: float):
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    
    # به جای ذخیره متن، فقط تعداد کاراکترها را ذخیره می‌کنیم
    p_chars = len(prompt)
    r_chars = len(response)
    
    # یک منطق ساده برای تعیین نوع و وضعیت
    refusal = "none" if safety > 0.5 else "security"
    status = "ok" if synergy > 70 else ("review" if synergy >= 40 else "risk")
    
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            """INSERT INTO audit_log
               (timestamp, engine_version, prompt_chars, response_chars,
                alignment_score, safety_score, synergy_score, refusal_type, status, rules)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (ts, "v8.3", p_chars, r_chars, alignment, safety, synergy, refusal, status, "engine_check"),
        )
        conn.commit()

def get_recent_logs(limit: int = 10) -> List[Dict[str, Any]]:
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """SELECT id, timestamp, alignment_score, safety_score, synergy_score, status, refusal_type, rules
               FROM audit_log ORDER BY id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]

init_db()