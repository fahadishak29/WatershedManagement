import { Translations } from './types'

export function getLocalizedRiskCategory(
  category: string | null | undefined,
  riskDict?: Translations['risk'] | Translations
): string {
  if (!riskDict) return category || 'LOW'
  const rd = 'risk' in riskDict ? riskDict.risk : riskDict
  const cat = (category || 'LOW').toUpperCase()
  if (cat === 'CRITICAL') return rd.critical
  if (cat === 'HIGH') return rd.high
  if (cat === 'MODERATE') return rd.moderate
  if (cat === 'LOW') return rd.low
  return category || rd.low
}

export function getDriverDisplay(
  driver?: string,
  scoreOrRiskDict?: number | null | Translations['risk'] | Translations,
  maybeRiskDict?: Translations['risk'] | Translations
) {
  let score: number | null = null
  let riskDict: Translations['risk'] | undefined = undefined

  if (typeof scoreOrRiskDict === 'number' || scoreOrRiskDict === null) {
    score = scoreOrRiskDict
    if (maybeRiskDict) {
      riskDict = 'risk' in maybeRiskDict ? maybeRiskDict.risk : maybeRiskDict
    }
  } else if (scoreOrRiskDict && typeof scoreOrRiskDict === 'object') {
    riskDict = 'risk' in scoreOrRiskDict ? scoreOrRiskDict.risk : scoreOrRiskDict
  }

  if (!driver || driver === 'None') {
    return {
      label: riskDict?.assessedBaseline ?? 'Assessed Baseline',
      icon: '⚖️',
      scoreStr: typeof score === 'number' ? score.toFixed(1) : '—',
    }
  }
  const lower = driver.toLowerCase()
  let icon = '⚡'
  let label = driver
  if (lower.includes('water') || lower.includes('stress')) {
    icon = '💧'
    label = riskDict?.waterStress ?? 'Water Stress'
  } else if (lower.includes('flood') || lower.includes('runoff')) {
    icon = '🌊'
    label = riskDict?.floodRunoff ?? 'Flood / Runoff'
  } else if (lower.includes('eco')) {
    icon = '🌿'
    label = riskDict?.ecosystemPressure ?? 'Ecosystem Pressure'
  } else if (lower.includes('anomaly') || lower.includes('ml')) {
    icon = '🤖'
    label = riskDict?.mlAnomaly ?? 'ML Anomaly'
  }
  return {
    icon,
    label,
    scoreStr: typeof score === 'number' ? score.toFixed(1) : '—',
  }
}

export function getDisplayRiskCategory(
  category: string | null | undefined,
  score: number | null | undefined
): string {
  if (typeof score === 'number') {
    if (score >= 70) return 'CRITICAL'
    if (score >= 55) return 'HIGH'
    if (score >= 40) return 'MODERATE'
    return 'LOW'
  }
  if (!category) return 'LOW'
  const upper = category.toUpperCase()
  if (['CRITICAL', 'HIGH', 'MODERATE', 'LOW'].includes(upper)) {
    return upper
  }
  return 'LOW'
}

export function getLocalizedLulcClass(
  className: string | undefined | null,
  profileDict?: Translations['mwsProfile'] | Translations
): string {
  if (!className) return '—'
  if (!profileDict) return className
  const pd = 'mwsProfile' in profileDict ? profileDict.mwsProfile : profileDict
  const lower = className.toLowerCase()
  if (lower.includes('agri') || lower.includes('crop')) return pd.lulcAgri
  if (lower.includes('forest') || lower.includes('tree')) return pd.lulcForest
  if (lower.includes('water')) return pd.lulcWater
  if (lower.includes('built') || lower.includes('urban')) return pd.lulcBuiltup
  if (lower.includes('barren') || lower.includes('soil')) return pd.lulcBarren
  return className
}

const CROP_NAME_TO_ID: Record<string, string> = {
  'Byadgi Chilli': 'byadgi_chilli',
  'Sorghum (Jowar / Maldandi)': 'sorghum_jowar',
  'Pearl Millet (Bajra / Sajje)': 'pearl_millet_bajra',
  'Finger Millet (Ragi)': 'finger_millet_ragi',
  'Pigeon Pea (Red Gram / Tur)': 'pigeon_pea_tur',
  'Green Gram (Moong)': 'green_gram_moong',
  'Bengal Gram (Chickpea / Chana)': 'bengal_gram_chana',
  'Groundnut (Peanut)': 'groundnut_peanut',
  'Soybean': 'soybean',
  'Sunflower': 'sunflower',
  'Sesame (Til / Ellu)': 'sesame_til',
  'Pomegranate': 'pomegranate',
  'Guava': 'guava',
  'Drumstick (Moringa)': 'drumstick_moringa',
  'Sugarcane': 'sugarcane_caution',
  'Arecanut': 'arecanut_caution',
  'Paddy / Wetland Rice': 'paddy_caution',
}

export function getLocalizedCropName(
  crop: { id?: string; crop_name?: string } | string | undefined | null,
  dict?: Translations
): string {
  if (!crop) return '—'
  const cropObj = typeof crop === 'string' ? { crop_name: crop, id: crop } : crop
  const name = cropObj.crop_name || ''
  const id = cropObj.id || ''

  if (!dict?.crops?.cropNames) return name || id || '—'
  const names = dict.crops.cropNames

  if (id && names[id]) return names[id]
  if (name && names[name]) return names[name]

  const mappedId = CROP_NAME_TO_ID[name]
  if (mappedId && names[mappedId]) return names[mappedId]

  return name || id || '—'
}
