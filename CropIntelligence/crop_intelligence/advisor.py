"""
High-Level Crop Advisor Service.

Orchestrates multi-criteria crop evaluations, watershed resolution,
and pluggable data provider integrations.
"""

import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List, Callable, Union

from .models import (
    WatershedConditions,
    WatershedCropAdvisory,
    CropRecommendation,
    CropCaution,
)
from .engine import CropSuitabilityEngine
from .catalog import REGIONAL_CROPS, CAUTION_CROP_REGISTRY

DEFAULT_DATA_DIR = Path(__file__).resolve().parent / "data"

class CropAdvisor:
    """
    Main entry point for agro-hydrological crop advisory services.
    
    Can operate in:
    1. Direct Evaluation Mode: Evaluate any arbitrary watershed conditions.
    2. Watershed Mode: Lookup conditions by canonical ID or MWS code from built-in sample data
       or a custom external data provider.
    """

    def __init__(
        self,
        engine: Optional[CropSuitabilityEngine] = None,
        custom_watersheds_path: Optional[Union[str, Path]] = None,
        data_provider: Optional[Callable[[str], Optional[WatershedConditions]]] = None,
    ):
        self.engine = engine or CropSuitabilityEngine()
        self.data_provider = data_provider
        self.watersheds_cache: Dict[str, Dict[str, Any]] = {}
        self._load_default_watersheds(custom_watersheds_path)

    def _load_default_watersheds(self, custom_path: Optional[Union[str, Path]] = None):
        """Loads benchmark micro-watershed baseline profiles."""
        path = Path(custom_path) if custom_path else DEFAULT_DATA_DIR / "sample_watersheds.json"
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self.watersheds_cache = json.load(f)
            except Exception as e:
                self.watersheds_cache = {}

    def get_catalog(self) -> List[Dict[str, Any]]:
        """Returns the full regional crop catalog."""
        return REGIONAL_CROPS

    def get_caution_crops(self) -> List[Dict[str, Any]]:
        """Returns the registry of restricted high-water crops."""
        return CAUTION_CROP_REGISTRY

    def evaluate_conditions(
        self,
        conditions: WatershedConditions,
        identifier: str = "custom_watershed",
        mws_code: str = "CUSTOM",
    ) -> WatershedCropAdvisory:
        """
        Directly evaluates suitability for explicitly provided environmental conditions.
        """
        water_summary, recommended, caution, practices = self.engine.evaluate(conditions)
        return WatershedCropAdvisory(
            id=identifier,
            MWS=mws_code,
            generated_at=datetime.now(timezone.utc).isoformat(),
            water_summary=water_summary,
            recommended_crops=recommended,
            caution_crops=caution,
            conservation_practices=practices,
            status="available"
        )

    def get_crop_advisory(self, identifier: str) -> Optional[WatershedCropAdvisory]:
        """
        Returns calibrated crop advisory for a micro-watershed (by canonical ID or display code).
        Tries custom data provider first, then falls back to internal benchmark cache.
        """
        # 1. Custom Provider Integration
        if self.data_provider:
            conditions = self.data_provider(identifier)
            if conditions:
                return self.evaluate_conditions(conditions, identifier=identifier, mws_code=identifier)

        # 2. Internal Pre-indexed Watershed Catalog
        entry = None
        if identifier in self.watersheds_cache:
            entry = self.watersheds_cache[identifier]
        else:
            # Check by mws_code
            for k, v in self.watersheds_cache.items():
                if v.get("mws_code", "").lower() == identifier.lower() or k.lower() == identifier.lower():
                    entry = v
                    break

        if not entry:
            return None

        actual_id = entry.get("id", identifier)
        actual_mws = entry.get("mws_code", identifier)

        conditions = WatershedConditions(
            water_stress_score=float(entry.get("water_stress_score", 50.0)),
            flood_risk_score=float(entry.get("flood_risk_score", 30.0)),
            rainfall_mm=entry.get("rainfall_mm"),
            rainfall_anomaly_sigma=entry.get("rainfall_anomaly_sigma", 0.0),
            wqi=entry.get("wqi", 70.0),
            wqi_category=entry.get("wqi_category", "Good"),
            tds_mg_l=float(entry.get("tds_mg_l", 450.0)),
            ph=float(entry.get("ph", 7.2)),
            slope_mean_deg=float(entry.get("slope_mean_deg", 4.5)),
            dominant_lulc=entry.get("dominant_lulc", "Agriculture"),
        )

        return self.evaluate_conditions(conditions, identifier=actual_id, mws_code=actual_mws)

    def list_available_watersheds(self) -> List[Dict[str, str]]:
        """Returns a list of all pre-indexed micro-watersheds."""
        return [
            {"id": k, "mws_code": v.get("mws_code", "")}
            for k, v in self.watersheds_cache.items()
        ]
