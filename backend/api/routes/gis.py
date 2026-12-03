"""
JalDrishti GIS & Spatial Intelligence API Routes.
Exposes WGS84 GeoJSON geometries for the 66 official micro-watersheds,
the Shiggaon Taluk administrative boundary, stream drainage network,
and spatial layer metadata for 2D/3D interactive mapping.
"""

from fastapi import APIRouter, Request
from typing import Dict, Any, List

router = APIRouter(prefix="/gis", tags=["GIS & Visualization"])

@router.get("/mws-boundaries")
def get_mws_boundaries(request: Request) -> Dict[str, Any]:
    """
    Returns GeoJSON FeatureCollection of all 66 micro-watershed boundary polygons in WGS84
    with embedded Model 1 LULC and Model 2 Risk Engine V4 properties.
    """
    return request.app.state.adapters["gis"].get_mws_geojson()

@router.get("/study-area")
def get_study_area(request: Request) -> Dict[str, Any]:
    """
    Returns GeoJSON FeatureCollection of the official Shiggaon Taluk boundary in WGS84.
    """
    return request.app.state.adapters["gis"].get_boundary_geojson()

@router.get("/streams")
def get_stream_network(request: Request) -> Dict[str, Any]:
    """
    Returns GeoJSON FeatureCollection of the stream and river drainage network
    across Shiggaon Taluk in WGS84.
    """
    return request.app.state.adapters["gis"].get_streams_geojson()

@router.get("/layers")
def get_spatial_layers_catalog(request: Request) -> Dict[str, Any]:
    """
    Returns metadata catalog of all spatial data layers available in JalDrishti:
    - 66 Micro-Watershed Boundaries (EPSG:4326 GeoJSON)
    - Shiggaon Taluk Study Area (EPSG:4326 GeoJSON)
    - Stream & Drainage Network Vector (EPSG:4326 GeoJSON)
    - Digital Elevation Model (GLO-30 DEM 30m resolution 3D terrain grid)
    - Historical Sentinel-2 LULC Baselines
    """
    gis = request.app.state.adapters["gis"]
    mws_json = gis.get_mws_geojson()
    streams_json = gis.get_streams_geojson()
    boundary_json = gis.get_boundary_geojson()

    return {
        "study_area": "Shiggaon Taluk, Haveri District, Karnataka",
        "coordinate_reference_system": "WGS 84 (EPSG:4326)",
        "project_native_crs": "WGS 84 / UTM Zone 43N (EPSG:32643)",
        "total_layers": 4,
        "layers": [
            {
                "id": "micro_watersheds",
                "name": "66 Micro-Watershed Boundaries",
                "type": "vector_polygon",
                "feature_count": len(mws_json.get("features", [])),
                "endpoint": "/api/gis/mws-boundaries",
                "attributes": ["id", "MWS", "area_km2", "risk_score", "risk_category", "health_index", "primary_driver", "forest_pct", "agriculture_pct", "stream_len_km", "drainage_density"]
            },
            {
                "id": "taluk_boundary",
                "name": "Shiggaon Taluk Study Area Boundary",
                "type": "vector_polygon",
                "feature_count": len(boundary_json.get("features", [])),
                "endpoint": "/api/gis/study-area",
                "attributes": ["taluk_name", "district", "state"]
            },
            {
                "id": "stream_network",
                "name": "Hydrological Stream Drainage Network",
                "type": "vector_linestring",
                "feature_count": len(streams_json.get("features", [])),
                "endpoint": "/api/gis/streams",
                "attributes": ["Strahler_Order", "Length_km", "Stream_Name"]
            },
            {
                "id": "glo30_dem_terrain",
                "name": "Copernicus GLO-30 DEM 3D Elevation Mesh",
                "type": "raster_elevation_grid",
                "resolution": "30 meters",
                "endpoint": "/data/shiggaon_dem_terrain.json",
                "attributes": ["elevation_min", "elevation_max", "slope_degrees", "triangulated_mesh"]
            }
        ]
    }
