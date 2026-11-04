import { ref, reactive, computed } from 'vue'
import { bootState, useFrappeApi } from './useFrappeApi'
import { showToast } from './useKeyboardEngine'

// Shared reactive state for USD / INR rates across the entire desk
export const dollarState = reactive({
  rate: 94.95,
  inrToUsd: 0.010532,
  date: '',
  lastUpdated: '',
  autoUpdateDaily: true,
  manualOverride: false,
  source: 'Frankfurter API / European Central Bank',
  status: 'Active',
  isLoading: false,
  isInitialized: false,
})

// Global active currency view mode: 'INR' (default) or 'USD'
const savedMode = typeof localStorage !== 'undefined' ? localStorage.getItem('brokerage_currency_mode') : null
export const currencyMode = ref(savedMode === 'USD' ? 'USD' : 'INR')

// Converter modal open/close ref
export const isConverterOpen = ref(false)

export function openDollarConverter() {
  isConverterOpen.value = true
}

export function closeDollarConverter() {
  isConverterOpen.value = false
}

export function setCurrencyMode(mode) {
  currencyMode.value = mode === 'USD' ? 'USD' : 'INR'
  if (typeof localStorage !== 'undefined') {
    localStorage.setItem('brokerage_currency_mode', currencyMode.value)
  }
  showToast(`Currency view switched to ${currencyMode.value === 'USD' ? 'US Dollar ($)' : 'Indian Rupee (₹)'}`)
}

export function toggleCurrencyMode() {
  setCurrencyMode(currencyMode.value === 'INR' ? 'USD' : 'INR')
}

export function useDollarRate() {
  const { call } = useFrappeApi()

  const applyRateData = (data) => {
    if (!data) return
    if (data.rate && Number(data.rate) > 0) {
      dollarState.rate = Number(data.rate)
      dollarState.inrToUsd = data.inr_to_usd ? Number(data.inr_to_usd) : Number((1 / data.rate).toFixed(6))
      dollarState.date = data.date || ''
      dollarState.lastUpdated = data.last_updated || ''
      dollarState.autoUpdateDaily = data.auto_update_daily ?? true
      dollarState.manualOverride = data.manual_override ?? false
      dollarState.source = data.source || 'Frankfurter API'
      dollarState.status = data.status || 'Active'
    }
  }

  const initDollarRate = async () => {
    if (dollarState.isInitialized) return

    // If bootState already has dollarRate, use it immediately
    if (bootState.dollarRate) {
      applyRateData(bootState.dollarRate)
      dollarState.isInitialized = true
      return
    }

    await fetchDollarRate(false)
    dollarState.isInitialized = true
  }

  const fetchDollarRate = async (force = false) => {
    dollarState.isLoading = true
    try {
      const endpoint = force
        ? 'brokerage_module.brokerage_module.api.refresh_dollar_rate'
        : 'brokerage_module.brokerage_module.api.get_dollar_rate'

      const res = await call(endpoint, {}, force ? 'POST' : 'GET')
      applyRateData(res)
      if (force) {
        showToast(`Dollar Rate Refreshed: $1 = ₹${dollarState.rate.toFixed(2)}`)
      }
    } catch (err) {
      console.warn('Failed to fetch dollar rate from backend:', err)
      if (!dollarState.rate) dollarState.rate = 94.95
    } finally {
      dollarState.isLoading = false
    }
  }

  // Conversion helpers
  const toUsd = (inrVal) => {
    const num = Number(inrVal) || 0
    if (!dollarState.rate || dollarState.rate <= 0) return 0
    return num / dollarState.rate
  }

  const toInr = (usdVal) => {
    const num = Number(usdVal) || 0
    return num * (dollarState.rate || 94.95)
  }

  const formatUsd = (usdVal, decimals = 2) => {
    const num = Number(usdVal) || 0
    return num.toLocaleString('en-US', {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    })
  }

  const formatInr = (inrVal, decimals = 2) => {
    const num = Number(inrVal) || 0
    return num.toLocaleString('en-IN', {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    })
  }

  const formatValue = (inrAmount, options = {}) => {
    const mode = options.currency || currencyMode.value
    if (mode === 'USD') {
      const usd = toUsd(inrAmount)
      return `$ ${formatUsd(usd, options.decimals ?? 2)}`
    }
    return `₹ ${formatInr(inrAmount, options.decimals ?? 2)}`
  }

  return {
    dollarState,
    currencyMode,
    isConverterOpen,
    openDollarConverter,
    closeDollarConverter,
    setCurrencyMode,
    toggleCurrencyMode,
    initDollarRate,
    fetchDollarRate,
    toUsd,
    toInr,
    formatUsd,
    formatInr,
    formatValue,
  }
}

