import { en } from '../lib/i18n/locales/en.ts'
import { kn } from '../lib/i18n/locales/kn.ts'
import { hi } from '../lib/i18n/locales/hi.ts'

function getKeys(obj, prefix = '') {
  let keys = []
  for (const [k, v] of Object.entries(obj)) {
    const fullKey = prefix ? `${prefix}.${k}` : k
    if (v && typeof v === 'object' && !Array.isArray(v)) {
      keys = keys.concat(getKeys(v, fullKey))
    } else {
      keys.push(fullKey)
    }
  }
  return keys
}

function getValue(obj, path) {
  const parts = path.split('.')
  let cur = obj
  for (const part of parts) {
    if (cur === undefined || cur === null) return undefined
    cur = cur[part]
  }
  return cur
}

const enKeys = new Set(getKeys(en))
const knKeys = new Set(getKeys(kn))
const hiKeys = new Set(getKeys(hi))

console.log(`Total Keys -> EN: ${enKeys.size}, KN: ${knKeys.size}, HI: ${hiKeys.size}`)

const missingInKn = [...enKeys].filter(k => !knKeys.has(k))
const missingInHi = [...enKeys].filter(k => !hiKeys.has(k))
const extraInKn = [...knKeys].filter(k => !enKeys.has(k))
const extraInHi = [...hiKeys].filter(k => !enKeys.has(k))

let hasError = false

if (missingInKn.length > 0) {
  console.error(`Missing in KN (${missingInKn.length}):`, missingInKn)
  hasError = true
}

if (missingInHi.length > 0) {
  console.error(`Missing in HI (${missingInHi.length}):`, missingInHi)
  hasError = true
}

if (extraInKn.length > 0) {
  console.warn(`Extra in KN (${extraInKn.length}):`, extraInKn)
}

if (extraInHi.length > 0) {
  console.warn(`Extra in HI (${extraInHi.length}):`, extraInHi)
}

// Check for empty strings in all locales
for (const localeName of ['en', 'kn', 'hi']) {
  const dict = localeName === 'en' ? en : localeName === 'kn' ? kn : hi
  for (const key of enKeys) {
    const val = getValue(dict, key)
    if (typeof val !== 'string' || val.trim().length === 0) {
      console.error(`Empty or non-string translation in ${localeName} for key: ${key}`)
      hasError = true
    }
  }
}

if (!hasError) {
  console.log('✅ ALL TRANSLATION DICTIONARIES ARE 100% COMPLETE WITH EXACT KEY PARITY!')
} else {
  process.exit(1)
}
