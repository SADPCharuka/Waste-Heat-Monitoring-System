from __future__ import annotations

import json
import random
import shutil
import subprocess
from datetime import datetime, timezone
from typing import Any

from .config import settings

try:
    import psutil  # type: ignore
except Exception:  # pragma: no cover
    psutil = None


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_cpu_temperature() -> float | None:
    try:
        output = subprocess.check_output(["vcgencmd", "measure_temp"], text=True).strip()
        # temp=46.7'C
        return float(output.split("=")[1].split("'")[0])
    except Exception:
        return None


def _read_system_metrics() -> dict[str, Any]:
    disk = shutil.disk_usage("/")

    cpu_percent = None
    ram_percent = None
    ram_used_mb = None
    ram_total_mb = None

    if psutil:
        cpu_percent = psutil.cpu_percent(interval=None)
        vm = psutil.virtual_memory()
        ram_percent = vm.percent
        ram_used_mb = round(vm.used / 1024 / 1024, 2)
        ram_total_mb = round(vm.total / 1024 / 1024, 2)

    return {
        "cpu_percent": cpu_percent,
        "ram_percent": ram_percent,
        "ram_used_mb": ram_used_mb,
        "ram_total_mb": ram_total_mb,
        "disk_percent": round((disk.used / disk.total) * 100, 2),
        "disk_used_gb": round(disk.used / 1024 / 1024 / 1024, 2),
        "disk_total_gb": round(disk.total / 1024 / 1024 / 1024, 2),
        "cpu_temperature_c": _read_cpu_temperature(),
    }


def _read_local_ina219() -> dict[str, Any]:
    try:
        import board  # type: ignore
        from adafruit_ina219 import INA219  # type: ignore
    except Exception as exc:
        raise RuntimeError(
            "INA219 libraries are missing. Install adafruit-blinka and adafruit-circuitpython-ina219 in the venv."
        ) from exc

    i2c = board.I2C()
    while not i2c.try_lock():
        pass
    try:
        devices = i2c.scan()
    finally:
        i2c.unlock()

    if 0x40 not in devices:
        raise RuntimeError("INA219 sensor not found at I2C address 0x40.")

    ina219 = INA219(i2c)
    return {
        "bus_voltage": round(float(ina219.bus_voltage), 2),
        "current_ma": round(float(ina219.current), 2),
        "power_mw": round(float(getattr(ina219, "power", 0.0)), 2),
        "shunt_voltage_mv": round(float(getattr(ina219, "shunt_voltage", 0.0)), 2),
    }


def _read_mock_sensor() -> dict[str, Any]:
    return {
        "bus_voltage": round(random.uniform(0.7, 1.2), 2),
        "current_ma": round(random.uniform(65.0, 90.0), 2),
        "power_mw": round(random.uniform(60.0, 120.0), 2),
        "shunt_voltage_mv": round(random.uniform(0.2, 1.5), 2),
    }


def read_local_payload() -> dict[str, Any]:
    payload: dict[str, Any] = {
        "source": "raspberry-pi-local",
        "device_name": settings.device_name,
        "timestamp": _utc_now(),
    }

    sensor_values: dict[str, Any] = {}
    sensor_error = None

    if settings.enable_local_ina219:
        try:
            sensor_values = _read_local_ina219()
        except Exception as exc:
            sensor_error = str(exc)
            print("INA219 ERROR:",exc)
            if settings.enable_mock_sensor:
                sensor_values = _read_mock_sensor()
    elif settings.enable_mock_sensor:
        sensor_values = _read_mock_sensor()

    payload.update(_read_system_metrics())
    payload.update(sensor_values)
    if sensor_error:
        payload["sensor_error"] = sensor_error

    payload["payload_json"] = json.dumps(payload)
    return payload


def normalize_ingest_payload(raw: dict[str, Any]) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "source": raw.get("source", "esp8266"),
        "device_name": raw.get("device_name", settings.device_name),
        "timestamp": raw.get("timestamp") or _utc_now(),
        "bus_voltage": raw.get("bus_voltage"),
        "current_ma": raw.get("current_ma"),
        "power_mw": raw.get("power_mw"),
        "shunt_voltage_mv": raw.get("shunt_voltage_mv"),
        "cpu_percent": raw.get("cpu_percent"),
        "ram_percent": raw.get("ram_percent"),
        "ram_used_mb": raw.get("ram_used_mb"),
        "ram_total_mb": raw.get("ram_total_mb"),
        "disk_percent": raw.get("disk_percent"),
        "disk_used_gb": raw.get("disk_used_gb"),
        "disk_total_gb": raw.get("disk_total_gb"),
        "cpu_temperature_c": raw.get("cpu_temperature_c"),
        "extra": raw.get("extra", {}),
    }
    payload["payload_json"] = json.dumps(raw)
    return payload
