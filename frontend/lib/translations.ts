import { Locale } from './i18n/types'

export type Language = Locale

export interface TranslationDictionary {
  brandSubtitle: string
  dataMode: string
  simulation: string
  liveIoT: string
  allMws: string
  loadingMws: string
  offlineMws: string
  screens: Record<string, string>
  cropScreenTitle: string
  cropScreenSubtitle: string
  selectCatchment: string
  waterStress: string
  rainfallAnomaly: string
  salinityPh: string
  slopeRunoff: string
  topCrop: string
  cautionHeader: string
  cautionSub: string
  seasonAll: string
  seasonKharif: string
  seasonRabi: string
  seasonSummer: string
  catAll: string
  catMillets: string
  catCash: string
  catPulses: string
  catOilseeds: string
  catHorticulture: string
  advantages: string
  irrigation: string
  whyFits: string
  conservationTitle: string
}

export const translations: Record<Language, TranslationDictionary> = {
  en: {
    brandSubtitle: 'WATERSHED INTELLIGENCE & NATURAL RESOURCE MANAGEMENT',
    dataMode: 'DATA MODE',
    simulation: 'Simulation',
    liveIoT: 'Live IoT',
    allMws: 'All Micro-watersheds (66 Units)',
    loadingMws: 'Loading 66 MWS...',
    offlineMws: 'MWS Unavailable (Offline)',
    screens: {
      Dashboard: 'Dashboard',
      'Water Quality': 'Water Quality',
      'Crop Intelligence': 'Crop Intelligence',
      'IoT Network': 'IoT Network',
      'Micro-Watershed Profile': 'Micro-Watershed Profile',
      'GIS Explorer': 'GIS Explorer',
      'LULC Analysis': 'LULC Analysis',
      'Field Observations': 'Field Observations',
      'Reports & Exports': 'Reports & Exports',
    },
    cropScreenTitle: 'Crop Intelligence & Water-Optimized Suggestions',
    cropScreenSubtitle: 'Calibrated crop suitability rankings, drought mitigation strategies, and irrigation prescriptions tailored to each micro-watershed.',
    selectCatchment: 'SELECT CATCHMENT:',
    waterStress: '💧 Water Stress',
    rainfallAnomaly: '🌧️ Rainfall Anomaly',
    salinityPh: '🧪 Salinity & pH',
    slopeRunoff: '⛰️ Slope & Runoff',
    topCrop: 'TOP RECOMMENDED CROP',
    cautionHeader: 'Restricted / High-Risk Crops for this Catchment',
    cautionSub: 'Intensive water-depleting crops that pose acute groundwater depletion risks under current water stress.',
    seasonAll: 'All Seasons',
    seasonKharif: 'Kharif (Monsoon)',
    seasonRabi: 'Rabi (Post-Monsoon)',
    seasonSummer: 'Summer / Perennial',
    catAll: 'All Types',
    catMillets: 'Millets & Cereals',
    catCash: 'Spices & Cash',
    catPulses: 'Pulses',
    catOilseeds: 'Oilseeds',
    catHorticulture: 'Horticulture',
    advantages: 'Agronomic Advantages',
    irrigation: 'Recommended Irrigation',
    whyFits: 'Why this fits',
    conservationTitle: 'Targeted Soil & Moisture Conservation Protocols',
  },
  kn: {
    brandSubtitle: 'ಜಲಾನಯನ ಗುಪ್ತಚರ ಮತ್ತು ನೈಸರ್ಗಿಕ ಸಂಪನ್ಮೂಲ ನಿರ್ವಹಣೆ',
    dataMode: 'ಡೇಟಾ ವಿಧಾನ',
    simulation: 'ಅನುಕರಣೆ',
    liveIoT: 'ನೇರ ಐಒಟಿ',
    allMws: 'ಎಲ್ಲಾ 66 ಕಿರು ಜಲಾನಯನಗಳು',
    loadingMws: '66 ಜಲಾನಯನಗಳನ್ನು ಲೋಡ್ ಮಾಡಲಾಗುತ್ತಿದೆ...',
    offlineMws: 'ಜಲಾನಯನ ಲಭ್ಯವಿಲ್ಲ (ಆಫ್‌ಲೈನ್)',
    screens: {
      Dashboard: 'ನಿಯಂತ್ರಣ ಫಲಕ',
      'Water Quality': 'ನೀರಿನ ಗುಣಮಟ್ಟ',
      'Crop Intelligence': 'ಬೆಳೆ ಸಲಹೆ',
      'IoT Network': 'ಐಒಟಿ ಜಾಲ',
      'Micro-Watershed Profile': 'ಜಲಾನಯನ ವಿವರ',
      'GIS Explorer': 'ಜಿಐಎಸ್ ನಕ್ಷೆ',
      'LULC Analysis': 'ಭೂ ಬಳಕೆ ವಿಶ್ಲೇಷಣೆ',
      'Field Observations': 'ಕ್ಷೇತ್ರ ವೀಕ್ಷಣೆ',
      'Reports & Exports': 'ವರದಿಗಳು',
    },
    cropScreenTitle: 'ಬೆಳೆ ಸಲಹೆ ಮತ್ತು ನೀರಿನ ದಕ್ಷತೆಯ ಶಿಫಾರಸುಗಳು',
    cropScreenSubtitle: 'ಪ್ರತಿ ಕಿರು ಜಲಾನಯನ ಪ್ರದೇಶಕ್ಕೆ ನಿಖರವಾದ ಬೆಳೆ ಸೂಕ್ತತೆ ಶ್ರೇಯಾಂಕಗಳು, ಬರ ಪರಿಹಾರ ತಂತ್ರಗಳು ಮತ್ತು ನೀರಾವರಿ ನಿಯಮಗಳು.',
    selectCatchment: 'ಜಲಾನಯನ ಪ್ರದೇಶವನ್ನು ಆಯ್ಕೆಮಾಡಿ:',
    waterStress: '💧 ನೀರಿನ ಒತ್ತಡ',
    rainfallAnomaly: '🌧️ ಮಳೆ ವ್ಯತ್ಯಯ',
    salinityPh: '🧪 ಲವಣಾಂಶ ಮತ್ತು pH',
    slopeRunoff: '⛰️ ಇಳಿಜಾರು ಮತ್ತು ಹರಿವು',
    topCrop: 'ಪ್ರಮುಖ ಶಿಫಾರಸು ಮಾಡಿದ ಬೆಳೆ',
    cautionHeader: 'ಈ ಜಲಾನಯನ ಪ್ರದೇಶದಲ್ಲಿ ನಿರ್ಬಂಧಿತ / ಹೆಚ್ಚಿನ ಅಪಾಯದ ಬೆಳೆಗಳು',
    cautionSub: 'ಪ್ರಸ್ತುತ ನೀರಿನ ಒತ್ತಡದ ಪರಿಸ್ಥಿತಿಯಲ್ಲಿ ಅಂತರ್ಜಲ ಕುಸಿತದ ಅಪಾಯವನ್ನು ಹೆಚ್ಚಿಸುವ ಅತಿಯಾದ ನೀರು ಬೇಡುವ ಬೆಳೆಗಳು.',
    seasonAll: 'ಎಲ್ಲಾ ಋತುಗಳು',
    seasonKharif: 'ಮುಂಗಾರು (ಖಾರೀಫ್)',
    seasonRabi: 'ಹಿಂಗಾರು (ರಬಿ)',
    seasonSummer: 'ಬೇಸಿಗೆ / ವಾರ್ಷಿಕ',
    catAll: 'ಎಲ್ಲಾ ವರ್ಗಗಳು',
    catMillets: 'ಸಿರಿಧಾನ್ಯ ಮತ್ತು ಆಹಾರ ಧಾನ್ಯಗಳು',
    catCash: 'ಮಸಾಲೆ ಮತ್ತು ವಾಣಿಜ್ಯ ಬೆಳೆಗಳು',
    catPulses: 'ಕಾಳುಗಳು',
    catOilseeds: 'ಎಣ್ಣೆಕಾಳುಗಳು',
    catHorticulture: 'ತೋಟಗಾರಿಕೆ ಬೆಳೆಗಳು',
    advantages: 'ಕೃಷಿ ತಾಂತ್ರಿಕ ಅನುಕೂಲಗಳು',
    irrigation: 'ಶಿಫಾರಸು ಮಾಡಿದ ನೀರಾವರಿ ವಿಧಾನ',
    whyFits: 'ಈ ಜಲಾನಯನಕ್ಕೆ ಏಕೆ ಸೂಕ್ತ',
    conservationTitle: 'ಉದ್ದೇಶಿತ ಮಣ್ಣು ಮತ್ತು ತೇವಾಂಶ ಸಂರಕ್ಷಣಾ ಪ್ರೋಟೋಕಾಲ್‌ಗಳು',
  },
  hi: {
    brandSubtitle: 'जलग್ರಹण खुफिया तंत्र',
    dataMode: 'डेटा मोड',
    simulation: 'सिमुलेशन',
    liveIoT: 'लाइव आईओटी',
    allMws: 'सभी सूक्ष्म-जलग्रहण (66 इकाइयां)',
    loadingMws: '66 जलग्रहण लोड हो रहे हैं...',
    offlineMws: 'जलग्रहण अनुपलब्ध (ऑफ़लाइन)',
    screens: {
      Dashboard: 'डैशबोर्ड',
      'Water Quality': 'जल गुणवत्ता',
      'Crop Intelligence': 'फसल बुद्धिमत्ता',
      'IoT Network': 'आईओटी नेटवर्क',
      'Micro-Watershed Profile': 'सूक्ष्म-जलग्रहण प्रोफ़ाइल',
      'GIS Explorer': 'जीआईएस एक्सप्लोरर',
      'LULC Analysis': 'भूमि उपयोग विश्लेषण',
      'Field Observations': 'क्षेत्रीय अवलोकन',
      'Reports & Exports': 'रिपोर्ट और निर्यात',
    },
    cropScreenTitle: 'फसल बुद्धिमत्ता और जल-अनुकूलित सुझाव',
    cropScreenSubtitle: 'प्रत्येक सूक्ष्म-जलग्रहण के अनुरूप सटीक फसल उपयुक्तता रैंकिंग, सूखा शमन रणनीतियाँ और सिंचाई निर्देश।',
    selectCatchment: 'जलग्रहण चुनें:',
    waterStress: '💧 जल तनाव',
    rainfallAnomaly: '🌧️ वर्षा विसंगति',
    salinityPh: '🧪 लवणता और pH',
    slopeRunoff: '⛰️ ढलान और अपवाह',
    topCrop: 'शीर्ष अनुशंसित फसल',
    cautionHeader: 'इस जलग्रहण के लिए प्रतिबंधित / उच्च जोखिम वाली फसलें',
    cautionSub: 'गंभीर भूजल क्षरण का जोखिम पैदा करने वाली अत्यधिक जल खपत वाली फसलें।',
    seasonAll: 'सभी मौसम',
    seasonKharif: 'खरीफ (मानसून)',
    seasonRabi: 'रबी (मानसून पश्चात)',
    seasonSummer: 'ग्रीष्म / बारहमासी',
    catAll: 'सभी प्रकार',
    catMillets: 'मोटे अनाज और खाद्यान्न',
    catCash: 'मसाले और नकदी फसलें',
    catPulses: 'दालें',
    catOilseeds: 'तिलहन',
    catHorticulture: 'बागवानी',
    advantages: 'कृषि संबंधी लाभ',
    irrigation: 'अनुशंसित सिंचाई',
    whyFits: 'यह क्यों उपयुक्त है',
    conservationTitle: 'लक्षित मृदा और नमी संरक्षण प्रोटोकॉल',
  },
}
