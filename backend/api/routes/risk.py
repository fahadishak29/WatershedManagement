"""
JalDrishti Watershed Risk Intelligence API Routes.
Exposes Model 2 Risk Engine V4 multi-hazard assessments, contributing drivers,
and longitudinal monthly trends for all 66 micro-watersheds of Shiggaon Taluk.
"""

from fastapi import APIRouter, HTTPException, Request, Query
from typing import Dict, Any, List, Optional
from ..schemas import WatershedRisk, MonthlyHealthPoint

router = APIRouter(prefix="/risk", tags=["Risk Intelligence"])

@router.get("", response_model=Dict[str, Any])
def get_all_risk_assessments(
    request: Request,
    risk_category: Optional[str] = Query(None, description="Filter by risk category (LOW, MODERATE, HIGH, CRITICAL)")
) -> Dict[str, Any]:
    """
    Returns risk scoring profiles across all 66 micro-watersheds.
    Includes overall catchment risk distribution and primary driver frequencies.
    """
    adapters = request.app.state.adapters
    m2 = adapters["model2"]
    gis = adapters["gis"]

    all_risk = m2.get_all_risk()
    id_map = gis.get_id_to_mws_map()

    items = []
    for mws_id, risk_data in all_risk.items():
        if risk_category and risk_data.risk_category.upper() != risk_category.upper():
            continue
        item = risk_data.model_dump()
        item["MWS"] = id_map.get(mws_id, risk_data.MWS or mws_id)
        items.append(item)

    return {
        "total_watersheds": len(items),
        "risk_distribution": m2.get_risk_distribution(),
        "primary_drivers": m2.get_primary_drivers(),
        "watersheds": items,
        "status": "available"
    }

@router.get("/{mws_identifier}", response_model=WatershedRisk)
def get_watershed_risk(mws_identifier: str, request: Request) -> WatershedRisk:
    """
    Returns the authoritative Model 2 Risk Engine V4 assessment for a specific micro-watershed.
    Accepts canonical GIS ID (e.g. g_mws.240575) or display code (e.g. 4D4F2m3).
    Includes water stress, flood risk, ecosystem risk, base risk, ML anomaly score,
    final risk score, and primary risk driver.
    """
    adapters = request.app.state.adapters
    m2 = adapters["model2"]
    gis = adapters["gis"]

    id_to_mws = gis.get_id_to_mws_map()
    mws_to_id = gis.get_mws_to_id_map()

    if mws_identifier in id_to_mws:
        actual_id = mws_identifier
        actual_mws = id_to_mws[mws_identifier]
    elif mws_identifier in mws_to_id:
        actual_id = mws_to_id[mws_identifier]
        actual_mws = mws_identifier
    else:
        raise HTTPException(
            status_code=404,
            detail=f"Micro-watershed '{mws_identifier}' not found among official 66 project units."
        )

    risk = m2.get_risk(actual_id)
    if not risk:
        raise HTTPException(status_code=404, detail=f"No risk assessment found for watershed '{mws_identifier}'")

    risk_dict = risk.model_dump()
    risk_dict["MWS"] = actual_mws
    return WatershedRisk(**risk_dict)

@router.get("/{mws_identifier}/trend", response_model=List[MonthlyHealthPoint])
def get_watershed_risk_trend(mws_identifier: str, request: Request) -> List[MonthlyHealthPoint]:
    """
    Returns 12-month historical monthly risk and health trend points for the selected micro-watershed.
    """
    adapters = request.app.state.adapters
    m2 = adapters["model2"]
    gis = adapters["gis"]

    mws_to_id = gis.get_mws_to_id_map()
    actual_id = mws_to_id.get(mws_identifier, mws_identifier)

    trend = m2.get_monthly_trend(actual_id)
    if trend is None:
        raise HTTPException(
            status_code=404,
            detail=f"Historical trend not available for micro-watershed '{mws_identifier}'"
        )
    return trend

