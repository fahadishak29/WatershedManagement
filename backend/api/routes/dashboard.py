"""
JalDrishti Dashboard API Routes.
Provides high-level catchment overview metrics, health indicators, risk distributions,
and integrated subsystem summaries across Shiggaon Taluk.
"""

from fastapi import APIRouter, Request
from typing import Dict, Any

router = APIRouter(prefix="/dashboard", tags=["Overview Dashboard"])

@router.get("")
def get_dashboard_overview(request: Request) -> Dict[str, Any]:
    """
    Returns aggregated basin-wide dashboard metrics for executive decision-makers:
    - Overall Basin Health Index & Risk Scoring
    - Multi-Hazard Risk Distribution (Critical, High, Moderate, Low counts)
    - Dominant Risk Drivers Breakdown
    - 12-Month Longitudinal Health & Risk Trend
    - Environmental Baselines (Slope, Elevation, Drainage, Rainfall, NDVI)
    - LULC & Water Quality Subsystem Status
    - IoT Edge Telemetry Status
    """
    adapters = request.app.state.adapters
    m2_adapter = adapters.get("model2")
    m1_adapter = adapters.get("model1")
    gis_adapter = adapters.get("gis")
    wq_adapter = adapters.get("water_quality")
    iot_engine = adapters.get("iot_engine")

    basin_summary = m2_adapter.get_basin_summary() if m2_adapter else None
    lulc_summary = m1_adapter.get_lulc_summary() if m1_adapter else None
    wq_summary = wq_adapter.get_water_quality_summary() if wq_adapter else None
    latest_iot = iot_engine.get_latest() if iot_engine else None

    # IoT status breakdown
    iot_status = {
        "status": "connected" if (latest_iot and not latest_iot.is_stale) else "simulation",
        "mode": "live" if (latest_iot and latest_iot.source == "live") else "simulation",
        "latest_device_id": latest_iot.device_id if latest_iot else "ESP32_SHIGGAON_NODE_01",
        "latest_alert_level": latest_iot.compound_alert_level if latest_iot else "NORMAL",
        "timestamp": latest_iot.timestamp if latest_iot else None,
    }

    return {
        "overview": {
            "watershed_count": basin_summary.watershed_count if basin_summary else 66,
            "total_area_km2": basin_summary.total_area_km2 if basin_summary else 966.2,
            "basin_health_index": basin_summary.basin_health_index if basin_summary else 52.8,
            "average_risk_score": basin_summary.average_risk_score if basin_summary else 47.2,
            "critical_count": basin_summary.critical_count if basin_summary else 5,
            "high_count": basin_summary.high_count if basin_summary else 15,
            "moderate_count": basin_summary.moderate_count if basin_summary else 17,
            "low_count": basin_summary.low_count if basin_summary else 29,
        },
        "risk_distribution": basin_summary.risk_distribution if basin_summary else {},
        "primary_risk_drivers": basin_summary.primary_risk_drivers if basin_summary else {},
        "monthly_trend": basin_summary.monthly_trend if basin_summary else [],
        "environmental_indicators": {
            "avg_slope_mean": basin_summary.avg_slope_mean if basin_summary else 8.1,
            "avg_elevation_mean": basin_summary.avg_elevation_mean if basin_summary else 631.1,
            "avg_drainage_density": basin_summary.avg_drainage_density if basin_summary else 0.207,
            "avg_stream_length_km": basin_summary.avg_stream_length_km if basin_summary else 3.03,
            "avg_ndvi": basin_summary.avg_ndvi if basin_summary else 0.443,
            "avg_rainfall_mm": basin_summary.avg_rainfall_mm if basin_summary else 0.8,
            "avg_rainfall_anomaly": basin_summary.avg_rainfall_anomaly if basin_summary else -2.17,
        },
        "lulc_summary": lulc_summary,
        "water_quality_summary": {
            "total_monitored_mws": wq_summary.total_monitored_mws if wq_summary else 66,
            "mean_wqi": wq_summary.mean_wqi if wq_summary else 76.7,
            "category_distribution": wq_summary.category_distribution if wq_summary else {},
            "data_mode": wq_summary.data_mode if wq_summary else "simulation",
        },
        "iot_network": iot_status,
        "status": "available"
    }

