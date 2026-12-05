import json
import sqlite3
from pathlib import Path
from threading import Lock
from .models import AuditResult

class AuditStore:
    def __init__(self, db_path: str = "data/voiceguard.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()
        with self._connect() as con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS audits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    call_id TEXT NOT NULL,
                    conversation_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    result_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            con.execute("CREATE INDEX IF NOT EXISTS idx_audits_status ON audits(status)")
            con.execute("CREATE INDEX IF NOT EXISTS idx_audits_call ON audits(call_id)")

    def _connect(self):
        con = sqlite3.connect(self.db_path, timeout=10)
        con.execute("PRAGMA journal_mode=WAL")
        return con

    def save(self, result: AuditResult):
        with self._lock, self._connect() as con:
            con.execute(
                "INSERT INTO audits(call_id, conversation_id, status, risk_score, result_json, created_at) VALUES(?,?,?,?,?,?)",
                (result.call_id, result.conversation_id, result.status,
                 result.risk_score, result.model_dump_json(), result.audited_at.isoformat())
            )

    def summary(self):
        with self._lock, self._connect() as con:
            rows = con.execute(
                "SELECT status, COUNT(*) FROM audits GROUP BY status"
            ).fetchall()
            total = con.execute("SELECT COUNT(*) FROM audits").fetchone()[0]
        counts = {status: count for status, count in rows}
        return {
            "total_audited": total,
            "passed": counts.get("PASS", 0),
            "review": counts.get("REVIEW", 0),
            "blocked": counts.get("BLOCK", 0),
        }

    def recent(self, limit: int = 50):
        with self._lock, self._connect() as con:
            rows = con.execute(
                "SELECT result_json FROM audits ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [json.loads(row[0]) for row in rows]
