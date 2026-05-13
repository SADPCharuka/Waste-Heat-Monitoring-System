from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from .config import settings


class Database:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sensor_readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    device_name TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    bus_voltage REAL,
                    current_ma REAL,
                    power_mw REAL,
                    shunt_voltage_mv REAL,
                    cpu_percent REAL,
                    ram_percent REAL,
                    ram_used_mb REAL,
                    ram_total_mb REAL,
                    disk_percent REAL,
                    disk_used_gb REAL,
                    disk_total_gb REAL,
                    cpu_temperature_c REAL,
                    payload_json TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def insert_reading(self, reading: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO sensor_readings (
                    source, device_name, timestamp,
                    bus_voltage, current_ma, power_mw, shunt_voltage_mv,
                    cpu_percent, ram_percent, ram_used_mb, ram_total_mb,
                    disk_percent, disk_used_gb, disk_total_gb, cpu_temperature_c,
                    payload_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    reading.get("source", "unknown"),
                    reading.get("device_name", settings.device_name),
                    reading["timestamp"],
                    reading.get("bus_voltage"),
                    reading.get("current_ma"),
                    reading.get("power_mw"),
                    reading.get("shunt_voltage_mv"),
                    reading.get("cpu_percent"),
                    reading.get("ram_percent"),
                    reading.get("ram_used_mb"),
                    reading.get("ram_total_mb"),
                    reading.get("disk_percent"),
                    reading.get("disk_used_gb"),
                    reading.get("disk_total_gb"),
                    reading.get("cpu_temperature_c"),
                    reading["payload_json"],
                ),
            )
            conn.commit()

    def get_recent_readings(self, limit: int = 60) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM sensor_readings ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows][::-1]

    def get_latest_reading(self) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sensor_readings ORDER BY id DESC LIMIT 1"
            ).fetchone()
        return dict(row) if row else None


db = Database(settings.db_path)
