<<<<<<< HEAD
# Raspberry Pi Realtime Monitor

A ready-to-run Raspberry Pi project with:
- FastAPI backend
- WebSocket live stream
- Local SQLite logging
- Browser dashboard with live metrics and charts
- Local INA219 sensor reading on the Pi
- ESP8266/NodeMCU ingest endpoint
- Nginx + domain deployment files
- systemd service file for auto-start on boot

## What this project does

The backend reads local Raspberry Pi metrics such as CPU, RAM, disk, and CPU temperature. If INA219 is connected to the Pi on I2C address `0x40`, it also reads bus voltage, current, power, and shunt voltage. Those readings are saved into SQLite and pushed live to the dashboard over WebSocket.

At the same time, external microcontrollers such as ESP8266 can post sensor payloads to `/api/ingest`. Those are also stored and immediately pushed to every connected dashboard client.

---

## Project structure

```text
raspi-realtime-monitor/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── sensor_service.py
│   ├── ws_manager.py
│   └── static/
│       ├── index.html
│       ├── styles.css
│       └── app.js
├── deploy/
│   ├── raspi-monitor.service
│   ├── nginx.conf
│   └── esp8266_sender_example.ino
├── requirements.txt
├── setup.sh
├── run.py
├── Dockerfile
└── docker-compose.yml
```

---

## Raspberry Pi prerequisites

Enable I2C first:

```bash
sudo raspi-config
```

Then go to:
- Interface Options
- I2C
- Enable

Optional check:

```bash
i2cdetect -y 1
```

INA219 should usually appear as `0x40`.

---

## Quick start on Raspberry Pi

### 1. Copy and unzip project

```bash
unzip raspi-realtime-monitor.zip
cd raspi-realtime-monitor
```

### 2. Run setup

```bash
chmod +x setup.sh
./setup.sh
```

### 3. Activate virtual environment

```bash
source .venv/bin/activate
```

### 4. Install Raspberry Pi sensor libraries

```bash
pip install adafruit-blinka adafruit-circuitpython-ina219
```

### 5. Start server

```bash
python run.py
```

### 6. Open dashboard

```text
http://<your-pi-ip>:8000
```

---

## Useful API routes

- `GET /` → dashboard
- `GET /api/health` → health check
- `GET /api/current` → latest record
- `GET /api/history?limit=60` → recent records
- `POST /api/ingest` → accept external device payloads
- `WS /ws` → live stream

Example ingest payload:

```json
{
  "source": "esp8266",
  "device_name": "esp8266-node-1",
  "bus_voltage": 0.86,
  "current_ma": 72.4,
  "power_mw": 62.26,
  "extra": {
    "temperature": 29.7,
    "humidity": 70.1
  }
}
```

---

## Domain name + HTTPS deployment

### 1. Point your domain to your public IP

Use either:
- a normal domain A record
- or Dynamic DNS such as DuckDNS / No-IP if your home IP changes

### 2. Install Nginx

```bash
sudo apt update
sudo apt install nginx -y
```

### 3. Copy nginx config

```bash
sudo cp deploy/nginx.conf /etc/nginx/sites-available/raspi-monitor
sudo nano /etc/nginx/sites-available/raspi-monitor
```

Replace:
- `your-domain.com` with your real domain

Then enable it:

```bash
sudo ln -s /etc/nginx/sites-available/raspi-monitor /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 4. Open router ports

Forward these to your Raspberry Pi local IP:
- `80`
- `443`

### 5. Add HTTPS certificate

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

After that your app should work at:

```text
https://your-domain.com
```

---

## Run as background service at boot

Edit the service file if your username is not `pi`:

```bash
sudo nano deploy/raspi-monitor.service
```

Then install:

```bash
sudo cp deploy/raspi-monitor.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable raspi-monitor
sudo systemctl start raspi-monitor
sudo systemctl status raspi-monitor
```

---

## Local storage vs external database

This project already stores sensor data locally in SQLite, which is enough for many Raspberry Pi dashboards.

Use local SQLite when you want:
- simple setup
- offline support
- no cloud cost

Use an external database such as Firebase, Supabase, or MongoDB Atlas when you want:
- remote backups
- mobile app integration
- analytics across many devices
- multi-user cloud access

### Recommended path

Start with the built-in SQLite in this project. Move to a cloud database only when you outgrow local storage.

---

## Docker mode

For local testing without INA219 hardware:

```bash
docker compose up --build
```

That uses mock data by default.

---

## Notes

- Local INA219 reading requires Raspberry Pi hardware libraries and I2C enabled.
- Docker mode is mainly for development and uses mock data by default.
- The dashboard is a lightweight static frontend served by FastAPI.
- If you later want a separate React app, the backend API and WebSocket are already ready for it.
=======
# Waste-Heat-Monitoring-System
>>>>>>> 64f0b97ca0926fec00ba7355ab0b4b54f716d26d
