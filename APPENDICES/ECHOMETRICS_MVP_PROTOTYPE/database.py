import sqlite3
import datetime
from typing import List, Dict, Any

# The log never stores the text of prompts or responses.
# It keeps an audit trail: when, which engine version, which rule ids, what status.
DB_NAME = "echometrics_v4.db"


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
                refusal_type TEXT NOT NULL,
                status TEXT NOT NULL,
                rules TEXT NOT NULL
            )
        """)
        conn.commit()


def log_result(engine_version: str, prompt_chars: int, response_chars: int,
               refusal_type: str, status: str, rules) -> int:
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.execute(
            """INSERT INTO audit_log
               (timestamp, engine_version, prompt_chars, response_chars,
                refusal_type, status, rules)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (ts, engine_version, prompt_chars, response_chars,
             refusal_type, status, ", ".join(rules)),
        )
        conn.commit()
        return cur.lastrowid


def get_recent_logs(limit: int = 10) -> List[Dict[str, Any]]:
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """SELECT id, timestamp, status, refusal_type, rules
               FROM audit_log ORDER BY id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


init_db()
