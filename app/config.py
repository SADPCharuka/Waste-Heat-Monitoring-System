from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _to_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))
    db_path: Path = Path(os.getenv("DB_PATH", "./sensor_data.db"))
    read_interval_seconds: float = float(os.getenv("READ_INTERVAL_SECONDS", "1.0"))
    enable_local_ina219: bool = _to_bool(os.getenv("ENABLE_LOCAL_INA219"), True)
    enable_mock_sensor: bool = _to_bool(os.getenv("ENABLE_MOCK_SENSOR"), False)
    device_name: str = os.getenv("DEVICE_NAME", "raspberry-pi-monitor")


settings = Settings()
