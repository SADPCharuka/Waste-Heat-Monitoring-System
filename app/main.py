from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .database import db
from .sensor_service import normalize_ingest_payload, read_local_payload
from .ws_manager import manager

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


async def local_sensor_loop() -> None:
    while True:
        try:
            payload = read_local_payload()
            db.insert_reading(payload)
            await manager.broadcast(payload)
        except Exception as exc:
            error_payload = {
                "source": "backend",
                "device_name": settings.device_name,
                "timestamp": __import__("datetime").datetime.utcnow().isoformat() + "Z",
                "error": str(exc),
            }
            await manager.broadcast(error_payload)
        await asyncio.sleep(settings.read_interval_seconds)


@asynccontextmanager
async def lifespan(_: FastAPI):
    task = asyncio.create_task(local_sensor_loop())
    try:
        yield
    finally:
        task.cancel()
        with suppress(asyncio.CancelledError):
            await task


app = FastAPI(title="Raspberry Pi Realtime Monitor", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def root() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health() -> dict:
    latest = db.get_latest_reading()
    return {
        "status": "ok",
        "device_name": settings.device_name,
        "latest_timestamp": latest.get("timestamp") if latest else None,
    }


@app.get("/api/current")
def current() -> dict:
    latest = db.get_latest_reading()
    if not latest:
        raise HTTPException(status_code=404, detail="No readings yet")
    return latest


@app.get("/api/history")
def history(limit: int = 60) -> list[dict]:
    limit = max(1, min(limit, 500))
    return db.get_recent_readings(limit=limit)


@app.post("/api/ingest")
async def ingest(payload: dict) -> dict:
    normalized = normalize_ingest_payload(payload)
    db.insert_reading(normalized)
    await manager.broadcast(normalized)
    return {"status": "saved", "timestamp": normalized["timestamp"]}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        latest = db.get_latest_reading()
        if latest:
            await websocket.send_json(latest)
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)
