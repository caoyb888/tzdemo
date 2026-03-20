# backend/data_recorder.py
"""推理结果记录模块，使用 SQLite 存储，零运维，Demo 够用。"""

import logging
import sqlite3
from typing import Any

import config
from model_inference import InferenceResult

log = logging.getLogger(__name__)


class DataRecorder:
    def __init__(self) -> None:
        self._db = config.DB_PATH

    def init_db(self) -> None:
        with sqlite3.connect(self._db) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS detections (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    ts         REAL    NOT NULL,
                    level_code TEXT    NOT NULL,
                    level_name TEXT    NOT NULL,
                    confidence REAL    NOT NULL,
                    alarm      INTEGER NOT NULL DEFAULT 0,
                    mode       TEXT    NOT NULL DEFAULT 'mock'
                )
            """)
        log.info("[数据库] 初始化完成: %s", self._db)

    def insert(self, result: InferenceResult, alarm: bool) -> None:
        with sqlite3.connect(self._db) as conn:
            conn.execute(
                "INSERT INTO detections"
                "(ts, level_code, level_name, confidence, alarm, mode) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (result.timestamp, result.level_code, result.level_name,
                 result.confidence, int(alarm), config.INFERENCE_MODE),
            )

    def query_recent(self, limit: int = 60) -> list[dict[str, Any]]:
        with sqlite3.connect(self._db) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM detections ORDER BY ts DESC LIMIT ?", (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    def stats_today(self) -> dict[str, Any]:
        with sqlite3.connect(self._db) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("""
                SELECT
                    COUNT(*)                          AS total,
                    SUM(alarm)                        AS alarms,
                    MIN(ts)                           AS first_ts,
                    MAX(ts)                           AS last_ts
                FROM detections
                WHERE ts > strftime('%s', 'now', 'start of day')
            """).fetchone()
        return dict(row) if row else {}
