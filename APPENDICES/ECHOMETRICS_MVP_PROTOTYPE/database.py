import sqlite3
import datetime
from typing import List, Dict, Any

# New file name on purpose: the old table also stored the full text.
# This version never stores the text of prompts or responses.
DB_NAME = "echometrics_v2.db"


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS collaboration_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                prompt_chars INTEGER NOT NULL,
                response_chars INTEGER NOT NULL,
                word_overlap REAL NOT NULL,
                keyword_check REAL NOT NULL,
                synergy_score INTEGER NOT NULL
            )
        """)
        conn.commit()


def log_collaboration(prompt: str, response: str, word_overlap: float,
                      keyword_check: float, synergy: int) -> int:
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.execute(
            """INSERT INTO collaboration_logs
               (timestamp, prompt_chars, response_chars, word_overlap, keyword_check, synergy_score)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (ts, len(prompt), len(response), word_overlap, keyword_check, synergy),
        )
        conn.commit()
        return cur.lastrowid


def get_recent_logs(limit: int = 10) -> List[Dict[str, Any]]:
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """SELECT id, timestamp, prompt_chars, response_chars,
                      word_overlap, keyword_check, synergy_score
               FROM collaboration_logs ORDER BY id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


init_db()
