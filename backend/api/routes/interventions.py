"""
JalDrishti Intervention Intelligence API Routes.
Provides basin-wide and micro-watershed specific intervention recommendations,
priority rankings, problem statements, recommended IoT monitoring sensors,
and expected conservation impacts grounded in actual environmental data.
"""

from fastapi import APIRouter, HTTPException, Request, Query
from typing import Dict, Any, List, Optional
from ..schemas import WatershedInterventions

router = APIRouter(prefix="/interventions", tags=["Intervention Planning"])

@router.get("", response_model=Dict[str, Any])
def get_all_interventions(
    request: Request,
    priority: Optional[str] = Query(None, description="Filter by priority level (e.g. CRITICAL, HIGH, MODERATE, ROUTINE, LOW)")
) -> Dict[str, Any]:
    """
    Returns intervention recommendations across all 66 micro-watersheds of Shiggaon Taluk.
    Includes priority tier breakdowns, dominant intervention categories,
    and specific actionable conservation plans.
    """
    adapters = request.app.state.adapters
    m2 = adapters["model2"]
    gis = adapters["gis"]

    all_interv = m2.get_all_interventions()
    id_map = gis.get_id_to_mws_map()

    items = []
    priority_counts: Dict[str, int] = {}
    intervention_types: Dict[str, int] = {}

    for mws_id, item in all_interv.items():
        mws_code = id_map.get(mws_id, item.MWS or mws_id)
        dump = item.model_dump()
        dump["MWS"] = mws_code

        # Tally priority
        p_lvl = (item.priority_level or item.risk_category or "ROUTINE").upper()
        priority_counts[p_lvl] = priority_counts.get(p_lvl, 0) + 1

        # Tally primary intervention type
        p_type = item.primary_intervention or "Catchment conservation"
        intervention_types[p_type] = intervention_types.get(p_type, 0) + 1

        if priority and p_lvl != priority.upper():
            continue

        items.append(dump)

    return {
        "total_watersheds": len(items),
        "priority_distribution": priority_counts,
        "dominant_intervention_types": intervention_types,
        "interventions": items,
        "status": "available"
    }

@router.get("/{mws_identifier}", response_model=WatershedInterventions)
def get_watershed_interventions(mws_identifier: str, request: Request) -> WatershedInterventions:
    """
    Returns specific intervention plan for a micro-watershed (by canonical ID or display code).
    Includes:
    - Identified watershed problems & dominant risk drivers
    - Primary, secondary, and long-term recommended structural/non-structural measures
    - Priority level and recommended response time
    - Tailored IoT sensor monitoring suite
    - Expected hydrological and conservation impacts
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
            detail=f"Micro-watershed '{mws_identifier}' not found in official 66 project units."
        )

    interv = m2.get_interventions(actual_id)
    if not interv:
        raise HTTPException(
            status_code=404,
            detail=f"Intervention recommendation not available for micro-watershed '{mws_identifier}'"
        )

    data = interv.model_dump()
    data["MWS"] = actual_mws
    return WatershedInterventions(**data)

