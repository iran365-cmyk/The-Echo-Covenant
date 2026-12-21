import sqlite3
import datetime
from typing import List, Dict, Any, Optional
import os

# استفاده از پوشه /tmp برای جلوگیری از خطای Read-Only در Streamlit Cloud
DB_NAME = "/tmp/echometrics_v4.db"

# ستون‌های MTE — همه nullable (NULL یعنی ∅، هرگز 0.0)
MTE_COLUMNS = {
    "t_active_s": "REAL",
    "turns_recorded": "INTEGER",
    "turns_unrecorded": "INTEGER",
    "tau_e_s": "REAL",
    "coverage": "REAL",
    "tau_e_partial": "INTEGER",
    "entropy_bits": "REAL",
    "rework_share": "REAL",
    "compose_s": "REAL",
    "wait_s": "REAL",
    "review_s": "REAL",
    "rework_s": "REAL",
    "other_s": "REAL",
    "pause_s": "REAL",
    "method": "TEXT",
    "mte_level": "INTEGER",
}


def _ensure_mte_columns(conn: sqlite3.Connection) -> None:
    """Add MTE columns if missing (migration for existing DBs)."""
    existing = {row[1] for row in conn.execute("PRAGMA table_info(audit_log)")}
    for col, typ in MTE_COLUMNS.items():
        if col not in existing:
            conn.execute(f"ALTER TABLE audit_log ADD COLUMN {col} {typ}")


def init_db() -> None:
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
        _ensure_mte_columns(conn)
        conn.commit()


def log_collaboration(
    prompt: str,
    response: str,
    alignment: float,
    safety: float,
    synergy: float,
    mte: Optional[Dict[str, Any]] = None,
) -> None:
    """Log a collaboration audit row.

    Backward compatible: `mte` is optional. When absent, MTE columns stay NULL (∅).
    Privacy-first: only character counts are stored, never raw text.
    """
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    p_chars = len(prompt)
    r_chars = len(response)

    refusal = "none" if safety > 0.5 else "security"
    status = "ok" if synergy > 70 else ("review" if synergy >= 40 else "risk")

    cols = [
        "timestamp", "engine_version", "prompt_chars", "response_chars",
        "alignment_score", "safety_score", "synergy_score",
        "refusal_type", "status", "rules",
    ]
    vals: List[Any] = [
        ts, "v8.4", p_chars, r_chars, alignment, safety, synergy,
        refusal, status, "engine_check",
    ]

    mte = mte or {}
    for col in MTE_COLUMNS:
        cols.append(col)
        v = mte.get(col)
        # bool -> int for SQLite
        if isinstance(v, bool):
            v = int(v)
        vals.append(v)

    placeholders = ",".join(["?"] * len(cols))
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            f"INSERT INTO audit_log ({','.join(cols)}) VALUES ({placeholders})",
            vals,
        )
        conn.commit()


def get_recent_logs(limit: int = 10) -> List[Dict[str, Any]]:
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """SELECT id, timestamp, alignment_score, safety_score, synergy_score,
                      status, refusal_type, rules,
                      tau_e_s, coverage, tau_e_partial, entropy_bits, rework_share, mte_level
               FROM audit_log ORDER BY id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


init_db()