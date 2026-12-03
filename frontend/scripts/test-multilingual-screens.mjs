import { LOCALES } from '../lib/i18n/LanguageContext.tsx'
import { getLocalizedRiskCategory, getDriverDisplay, getLocalizedLulcClass, getDisplayRiskCategory, getLocalizedCropName } from '../lib/i18n/utils.ts'

console.log('Testing Multilingual Screen Translations across English, Kannada, and Hindi...\n')

const testLocales = ['en', 'kn', 'hi']
const screens = [
  'Dashboard',
  'Crop Intelligence',
  'Water Quality',
  'IoT Network',
  'Micro-Watershed Profile',
  'GIS Explorer',
  'LULC Analysis',
  'Field Observations',
  'Reports & Exports',
]

for (const loc of testLocales) {
  const dict = LOCALES[loc]
  console.log(`=== TESTING LOCALE: ${loc.toUpperCase()} ===`)
  
  // 1. Navigation items
  console.log(`[Nav] Dashboard: "${dict.header.navDashboard}" | Crop: "${dict.header.navCropIntelligence}" | WQ: "${dict.header.navWaterQuality}" | GIS: "${dict.header.navGisExplorer}" | Reports: "${dict.header.navReports}"`)
  if (!dict.header.navDashboard || !dict.header.navCropIntelligence) throw new Error(`Missing nav translation in ${loc}`)

  // 2. Sidebar screen labels
  for (const s of screens) {
    const keyMap = {
      'Dashboard': dict.sidebar.dashboard,
      'Crop Intelligence': dict.sidebar.cropIntelligence,
      'Water Quality': dict.sidebar.waterQuality,
      'IoT Network': dict.sidebar.iotNetwork,
      'Micro-Watershed Profile': dict.sidebar.mwsProfile,
      'GIS Explorer': dict.sidebar.gisExplorer,
      'LULC Analysis': dict.sidebar.lulcAnalysis,
      'Field Observations': dict.sidebar.fieldObs,
      'Reports & Exports': dict.sidebar.reports,
    }
    const label = keyMap[s]
    if (!label) throw new Error(`Missing sidebar label for screen "${s}" in ${loc}`)
  }
  console.log(`[Sidebar] All ${screens.length} screens localized successfully.`)

  // 3. Crop Intelligence translations
  console.log(`[Crops] Eyebrow: "${dict.crops.eyebrow}" | Water Stress: "${dict.crops.waterStressMetric}" | Decision Support: "${dict.crops.decisionSupportEngine}"`)
  const cropNames = Object.keys(dict.crops.cropNames)
  if (cropNames.length < 10) throw new Error(`Crop names incomplete in ${loc}`)
  console.log(`[Crops] ${cropNames.length} regional crops localized (e.g. Groundnut: "${getLocalizedCropName('Groundnut (Peanut)', dict)}")`)

  // 4. GIS Map controls & tooltips
  console.log(`[GIS] Search: "${dict.gis.searchPlaceholder}" | Legend Critical: "${dict.gis.legendCritical}" | North: "${dict.gis.northIndicator}"`)

  // 5. Dynamic utilities (Risk Category, Driver, LULC Class)
  for (const cat of ['CRITICAL', 'HIGH', 'MODERATE', 'LOW']) {
    const localizedCat = getLocalizedRiskCategory(cat, dict)
    if (!localizedCat) throw new Error(`Failed localized risk category for ${cat} in ${loc}`)
  }
  const sampleDriver = getDriverDisplay('Water Stress', dict)
  const sampleLulc = getLocalizedLulcClass('Agriculture', dict)
  console.log(`[Dynamic] Risk Category HIGH: "${getLocalizedRiskCategory('HIGH', dict)}" | Driver "Water Stress": "${sampleDriver.icon} ${sampleDriver.label}" | LULC "Agriculture": "${sampleLulc}"`)

  // 6. Subscreens (LULC, WQ, IoT, Field Observations, Reports)
  if (!dict.subscreens.lulcTitle || !dict.subscreens.wqTitle || !dict.subscreens.iotTitle || !dict.subscreens.fieldObsTitle || !dict.subscreens.reportsTitle) {
    throw new Error(`Subscreen titles incomplete in ${loc}`)
  }
  console.log(`[Subscreens] LULC: "${dict.subscreens.lulcTitle}" | WQ: "${dict.subscreens.wqTitle}" | IoT: "${dict.subscreens.iotTitle}" | Field: "${dict.subscreens.fieldObsTitle}" | Reports: "${dict.subscreens.reportsTitle}"\n`)
}

console.log('✅ ALL TEST SUITES PASSED FOR ENGLISH, KANNADA, AND HINDI!')
