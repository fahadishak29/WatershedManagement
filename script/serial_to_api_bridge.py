#!/usr/bin/env python3
"""
Serial/USB to Shiggaon Watershed Intelligence API Gateway Bridge.
Reads telemetry JSON over USB Serial from Arduino / ESP32 / Raspberry Pi
and posts it to the FastAPI backend.
"""

import sys
import re
import time
import json
from datetime import datetime
import requests
import argparse

DEFAULT_API_URL = "http://127.0.0.1:8000/api/v1/telemetry"


def post_payload(api_url: str, payload: dict):
    response = requests.post(api_url, json=payload, timeout=5)
    if response.status_code == 200:
        res_data = response.json()
        print(
            f"✓ Ingested to API | MWS: {res_data.get('MWS')} | "
            f"Live Risk: {res_data.get('live_risk_score')} ({res_data.get('live_risk_category')})",
            flush=True,
        )
        return res_data
    print(f"✗ API Error {response.status_code}: {response.text}", flush=True)
    return None


def main():
    parser = argparse.ArgumentParser(description="Bridge Serial IoT readings to Shiggaon API")
    parser.add_argument("--port", type=str, default="/dev/tty.usbmodem14101", help="Serial port (e.g. /dev/ttyUSB0, COM3)")
    parser.add_argument("--baud", type=int, default=115200, help="Baud rate (default 115200)")
    parser.add_argument("--api", type=str, default=DEFAULT_API_URL, help="Target API endpoint")
    args = parser.parse_args()

    try:
        import serial
    except ImportError:
        print("Pyserial is required for USB serial reading. Install with: pip install pyserial")
        sys.exit(1)

    print(f"Connecting to Serial Port {args.port} at {args.baud} baud...")
    try:
        ser = serial.Serial(args.port, args.baud, timeout=2)
        time.sleep(2)
        print("Connected! Listening for sensor telemetry packets...")
    except Exception as e:
        print(f"Error opening serial port {args.port}: {e}")
        sys.exit(1)

    current_data = {
        "device_id": "ESP32_SHIGGAON_NODE_01",
        "mws_code": "4D4F2m3",
        "id": "g_mws.240575",
        "rainfall_mm_hr": 0.0,
        "rainfall_mm": 0.0,
        "soil_moisture_pct": 0.0,
        "water_level_cm": 0.0,
        "turbidity_ntu": 0.0,
        "ph": 7.4,
        "air_temperature_c": 28.0,
        "humidity_pct": 65.0,
        "water_temperature_c": 26.0,
    }
    initial_rainfall_offset = None
    last_sent = 0.0
    has_formatted_reading = False

    while True:
        try:
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if not line:
                continue
            print(f"Serial Raw: {line}", flush=True)

            # Support raw JSON lines and ESP32 "SENSOR VALUES: {...}" lines
            json_candidate = None
            if line.startswith("{") and line.endswith("}"):
                json_candidate = line
            elif "SENSOR VALUES:" in line:
                idx = line.find("{")
                if idx != -1 and line.endswith("}"):
                    json_candidate = line[idx:]

            if json_candidate:
                sanitized = re.sub(r":\s*(?:nan|inf|-inf)\b", ":null", json_candidate, flags=re.IGNORECASE)
                data = json.loads(sanitized)
                post_payload(args.api, data)
                last_sent = time.time()
                has_formatted_reading = False
                continue

            # Support formatted ESP32 terminal lines from scripts/esp32_telemetry_node.ino
            m_dam = re.search(r"Check-Dam Capacity\s*:\s*([0-9\.]+)", line, re.IGNORECASE)
            if m_dam:
                current_data["water_level_cm"] = float(m_dam.group(1))
                has_formatted_reading = True

            m_rain = re.search(r"Precipitation Gauge\s*:\s*([0-9\.]+)", line, re.IGNORECASE)
            if m_rain:
                parsed_rain = float(m_rain.group(1))
                if initial_rainfall_offset is None:
                    initial_rainfall_offset = parsed_rain
                session_rain = round(max(0.0, parsed_rain - initial_rainfall_offset), 2)
                current_data["rainfall_mm"] = session_rain
                current_data["rainfall_mm_hr"] = session_rain
                has_formatted_reading = True

            m_soil = re.search(r"Soil Saturation Index\s*:\s*([0-9\.]+)", line, re.IGNORECASE)
            if m_soil:
                current_data["soil_moisture_pct"] = float(m_soil.group(1))
                has_formatted_reading = True

            m_turb = re.search(r"Topsoil Siltation.*?:\s*([0-9\.]+)", line, re.IGNORECASE)
            if m_turb:
                current_data["turbidity_ntu"] = float(m_turb.group(1))
                has_formatted_reading = True

            m_ph = re.search(r"Runoff Stream Acidity\s*:\s*([0-9\.]+)", line, re.IGNORECASE)
            if m_ph:
                current_data["ph"] = float(m_ph.group(1))
                has_formatted_reading = True

            m_temp = re.search(r"Canopy Air Temp\s*:\s*([0-9\.]+)", line, re.IGNORECASE)
            if m_temp:
                current_data["air_temperature_c"] = float(m_temp.group(1))
                current_data["water_temperature_c"] = round(float(m_temp.group(1)) - 1.5, 1)
                has_formatted_reading = True

            m_hum = re.search(r"Canopy Air Humidity\s*:\s*([0-9\.]+)", line, re.IGNORECASE)
            if m_hum:
                current_data["humidity_pct"] = float(m_hum.group(1))
                has_formatted_reading = True

            m_wtemp = re.search(r"Reservoir (?:Fluid|Liquid).*?:\s*([0-9\.]+)", line, re.IGNORECASE)
            if m_wtemp:
                current_data["water_temperature_c"] = float(m_wtemp.group(1))
                has_formatted_reading = True

            now = time.time()
            if has_formatted_reading and (now - last_sent >= 2.0):
                last_sent = now
                has_formatted_reading = False
                current_data["timestamp"] = datetime.now().isoformat()
                post_payload(args.api, current_data)

        except KeyboardInterrupt:
            print("\nExiting IoT Serial Bridge.")
            break
        except Exception as e:
            print(f"Bridge error: {e}", flush=True)

if __name__ == "__main__":
    main()
