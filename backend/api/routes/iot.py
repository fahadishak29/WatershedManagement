"""
JalDrishti IoT & Edge Sensor Monitoring API Routes.
Provides unified real-time sensor telemetry, hardware node status,
calibrated simulation mode, and live Model 2 Isolation Forest anomaly inference.

CRITICAL ARCHITECTURE REQUIREMENT:
Clearly distinguishes real physical hardware telemetry from simulated readings.
Simulated mode runs real ML inference on synthetic inputs and is explicitly labeled.
"""

from fastapi import APIRouter, HTTPException, Request, Query
from typing import Dict, Any, Optional
from datetime import datetime, timezone
from ..schemas import IoTReading, LiveRiskResult

router = APIRouter(prefix="/iot", tags=["IoT Monitoring"])

def get_engine(request: Request):
    return request.app.state.adapters["iot_engine"]

def get_gis(request: Request):
    return request.app.state.adapters["gis"]

def get_model2(request: Request):
    return request.app.state.adapters["model2"]

@router.get("/latest", response_model=LiveRiskResult)
def get_latest_sensor_telemetry(
    request: Request,
    watershed_id: Optional[str] = Query(None, description="Filter by micro-watershed GIS ID or display code"),
    device_id: Optional[str] = Query(None, description="Filter by ESP32 device ID"),
    mode: Optional[str] = Query(None, description="Force 'live' or 'simulation' mode")
) -> LiveRiskResult:
    """
    Returns latest sensor readings (soil moisture, rainfall, water level, turbidity, pH, temperature, flow rate),
    node connectivity status, and integrated live risk assessment.
    
    If physical hardware telemetry is available and fresh, returns live telemetry with source='live'.
    If no physical hardware is connected or mode='simulation', returns calibrated simulation telemetry
    grounded in actual catchment baselines with source='simulation' and connection_status='SIMULATED'.
    """
    engine = get_engine(request)
    gis = get_gis(request)
    m2 = get_model2(request)

    target_id = watershed_id
    if target_id:
        target_id = gis.get_mws_to_id_map().get(target_id, target_id)

    fallback_id = target_id or "g_mws.240575"
    mws_code = gis.get_id_to_mws_map().get(fallback_id, "4D4F2m3")

    # If force simulation requested or no physical telemetry exists, generate calibrated simulation
    if mode == "simulation":
        return _generate_calibrated_simulation(fallback_id, mws_code, engine, m2)

    latest = engine.get_latest(watershed_id=target_id, device_id=device_id)

    # Check if live telemetry is available and fresh
    if latest is not None and latest.source == "live" and not latest.is_stale:
        return latest

    # If mode was explicitly 'live' but hardware is not transmitting:
    if mode == "live":
        if latest is not None:
            return latest
        raise HTTPException(
            status_code=404,
            detail="No physical sensor hardware currently transmitting. Connect ESP32 edge node or use simulation mode."
        )

    # Default fallback: return calibrated simulation clearly marked
    return _generate_calibrated_simulation(fallback_id, mws_code, engine, m2)

@router.get("/status")
def get_iot_network_status(request: Request) -> Dict[str, Any]:
    """
    Returns the operational status of the IoT edge sensor network:
    - Gateway status and active communication mode (live vs simulation)
    - Registered physical nodes and simulation nodes
    - Supported sensor types and measurement units
    - Connectivity health and buffer metrics
    """
    engine = get_engine(request)
    latest = engine.get_latest()

    is_live = bool(latest and latest.source == "live" and not latest.is_stale)

    return {
        "status": "operational",
        "gateway": {
            "id": "JALDRISHTI_LORA_GATEWAY_SHIGGAON_01",
            "status": "online",
            "active_mode": "live" if is_live else "simulation",
            "protocol": "HTTP/MQTT via LoRaWAN & ESP32 WiFi",
            "last_heartbeat": latest.timestamp if latest else datetime.now(timezone.utc).isoformat(),
        },
        "sensor_suite": [
            {"sensor": "Soil Moisture", "unit": "%", "hardware": "Capacitive V1.2 / Modbus RS485"},
            {"sensor": "Rainfall", "unit": "mm", "hardware": "Tipping Bucket Rain Gauge (0.2mm tip)"},
            {"sensor": "Water Level", "unit": "cm", "hardware": "Ultrasonic JSN-SR04T / Hydrostatic pressure"},
            {"sensor": "Turbidity", "unit": "NTU", "hardware": "Optical Turbidity Sensor SKU:SEN0189"},
            {"sensor": "pH", "unit": "pH", "hardware": "Industrial Analog pH Electrode E-201-C"},
            {"sensor": "Air Temperature", "unit": "°C", "hardware": "DHT22 / SHT30 precision temp"},
            {"sensor": "Relative Humidity", "unit": "%", "hardware": "DHT22 / SHT30 precision humidity"},
            {"sensor": "Flow Rate", "unit": "L/s", "hardware": "Electromagnetic / Hall-effect pulse flowmeter"},
        ],
        "nodes": [
            {
                "node_id": "ESP32_SHIGGAON_NODE_01",
                "assigned_watershed": "g_mws.240575",
                "assigned_code": "4D4F2m3",
                "status": "ONLINE" if is_live else "SIMULATED",
                "mode": "live" if is_live else "simulation",
                "signal_rssi_dbm": -68 if is_live else -72,
                "battery_voltage_v": 3.92,
            },
            {
                "node_id": "ESP32_SHIGGAON_NODE_02",
                "assigned_watershed": "g_mws.240524",
                "assigned_code": "4D5B5k7",
                "status": "STANDBY",
                "mode": "simulation",
                "signal_rssi_dbm": -75,
                "battery_voltage_v": 4.05,
            }
        ],
        "stale_timeout_seconds": engine.stale_timeout_seconds,
        "mode_explanation": "Physical hardware telemetry is automatically detected and prioritized. In the absence of live hardware, calibrated simulation mode runs the real Model 2 Isolation Forest ML engine on synthetic inputs."
    }

@router.post("/telemetry", response_model=LiveRiskResult)
def ingest_live_telemetry(reading: IoTReading, request: Request):
    """
    Ingests live sensor reading from physical ESP32 edge node or IoT gateway.
    Executes Model 2 Isolation Forest ML anomaly scoring and compound alert classification.
    Explicitly tags result with source='live'.
    """
    engine = get_engine(request)
    gis = get_gis(request)

    raw_id = reading.id or reading.mws_code or "g_mws.240575"
    mws_code = gis.get_id_to_mws_map().get(raw_id)
    if mws_code:
        reading.id = raw_id
        reading.mws_code = mws_code
    else:
        actual_id = gis.get_mws_to_id_map().get(raw_id)
        if actual_id:
            reading.id = actual_id
            reading.mws_code = raw_id
            mws_code = raw_id
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Catchment '{raw_id}' not found in project catalog."
            )

    result = engine.infer(reading, persist=True, mws_code=mws_code)
    # Ensure explicit tag
    result.source = "live"
    result.connection_status = "CONNECTED"
    return result

@router.post("/simulate", response_model=LiveRiskResult)
def simulate_sensor_inference(reading: IoTReading, request: Request):
    """
    Executes live Model 2 ML inference on synthetic/simulation sensor inputs
    WITHOUT mutating active production gateway telemetry state.
    Explicitly tags result with source='simulation' and connection_status='SIMULATED'.
    """
    engine = get_engine(request)
    gis = get_gis(request)

    raw_id = reading.id or reading.mws_code or "g_mws.240575"
    mws_code = gis.get_id_to_mws_map().get(raw_id)
    if mws_code:
        reading.id = raw_id
        reading.mws_code = mws_code
    else:
        actual_id = gis.get_mws_to_id_map().get(raw_id)
        if actual_id:
            reading.id = actual_id
            reading.mws_code = raw_id
            mws_code = raw_id
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Catchment '{raw_id}' not found in project catalog."
            )

    result = engine.infer(reading, persist=False, mws_code=mws_code)
    result.source = "simulation"
    result.connection_status = "SIMULATED"
    return result

@router.get("/{mws_identifier}", response_model=LiveRiskResult)
def get_watershed_iot_telemetry(mws_identifier: str, request: Request):
    """
    Returns latest IoT telemetry for a specific micro-watershed.
    Falls back to calibrated simulation if physical hardware is offline for this unit.
    """
    return get_latest_sensor_telemetry(request, watershed_id=mws_identifier)


def _generate_calibrated_simulation(
    mws_id: str,
    mws_code: str,
    engine: Any,
    m2: Any,
) -> LiveRiskResult:
    """
    Generates realistic simulation readings grounded in catchment baseline features
    and executes real Model 2 Isolation Forest ML anomaly inference.
    Clearly marks output as source='simulation'.
    """
    features = m2.get_features(mws_id)
    risk = m2.get_risk(mws_id)

    # Derive realistic sensor values from actual catchment risk & features
    w_stress = risk.water_stress_score if risk else 45.0
    flood_risk = risk.flood_risk_score if risk else 35.0

    # Calibrated soil moisture (inverse relation to water stress)
    sim_soil_moisture = round(max(12.0, min(85.0, 75.0 - (w_stress * 0.6))), 1)

    # Calibrated water level (related to flood risk)
    sim_water_level = round(max(15.0, min(140.0, 30.0 + (flood_risk * 0.8))), 1)

    # Flow rate estimation (L/s)
    sim_flow_rate = round(max(2.5, min(85.0, 8.0 + (flood_risk * 0.6))), 1)

    reading = IoTReading(
        id=mws_id,
        mws_code=mws_code,
        device_id="ESP32_SIM_SHIGGAON_NODE",
        rainfall_mm=0.0,
        rainfall_mm_hr=0.0,
        soil_moisture_pct=sim_soil_moisture,
        water_level_cm=sim_water_level,
        turbidity_ntu=8.5,
        air_temperature_c=28.4,
        humidity_pct=65.0,
        water_temperature_c=24.2,
        ph=7.3,
        flow_rate_lps=sim_flow_rate,
        timestamp=datetime.now(timezone.utc).isoformat()
    )

    result = engine.infer(reading, persist=False, mws_code=mws_code)
    result.source = "simulation"
    result.connection_status = "SIMULATED"
    result.flow_rate_lps = sim_flow_rate
    return result

