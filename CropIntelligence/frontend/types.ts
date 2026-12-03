export type CropSuitabilityTier =
  | 'OPTIMAL'
  | 'HIGHLY_SUITABLE'
  | 'MODERATELY_SUITABLE'
  | 'CONDITIONAL'
  | 'NOT_RECOMMENDED'

export type WaterRequirementTier =
  | 'VERY_LOW'
  | 'LOW'
  | 'LOW_MODERATE'
  | 'MODERATE'
  | 'HIGH'
  | 'VERY_HIGH'

export type DataStatus = 'loading' | 'available' | 'unavailable' | 'empty'

export interface CropRecommendation {
  crop_name: string
  local_name: string
  category: string
  season: string
  suitability_score: number
  suitability_tier: CropSuitabilityTier
  water_requirement_mm: string
  water_tier: WaterRequirementTier
  water_stress_rationale: string
  recommended_irrigation: string
  salinity_tolerance: string
  risk_management_tips: string
  key_advantages: string[]
}

export interface CropCaution {
  crop_name: string
  risk_level: 'CRITICAL_RISK' | 'HIGH_RISK' | 'MODERATE_RISK'
  water_deficit_hazard: string
  depletion_impact: string
  alternative_suggestion: string
}

export interface WatershedWaterSummary {
  water_stress_score: number
  water_stress_level: 'LOW' | 'MODERATE' | 'HIGH' | 'CRITICAL'
  flood_risk_score: number
  flood_risk_level: 'LOW' | 'MODERATE' | 'HIGH' | 'CRITICAL'
  rainfall_mm?: number | null
  rainfall_anomaly_sigma?: number | null
  wqi?: number | null
  wqi_category?: string | null
  tds_mg_l?: number | null
  ph?: number | null
  slope_mean_deg?: number | null
  dominant_lulc?: string | null
  irrigation_advisory: string
}

export interface WatershedCropAdvisory {
  id: string
  MWS: string
  generated_at: string
  water_summary: WatershedWaterSummary
  recommended_crops: CropRecommendation[]
  caution_crops: CropCaution[]
  conservation_practices: string[]
  status: DataStatus | string
}

export interface CropCatalogItem {
  id: string
  crop_name: string
  local_name: string
  category: string
  season: string
  base_water_min_mm: number
  base_water_max_mm: number
  water_tier: WaterRequirementTier
  min_water_stress: number
  max_water_stress: number
  optimal_water_stress: [number, number]
  max_flood_risk: number
  optimal_ph_range: [number, number]
  max_tds: number
  max_slope: number
  salinity_tolerance: string
  recommended_irrigation: string
  key_advantages: string[]
  risk_management: string
  stress_rationale_template: string
}
