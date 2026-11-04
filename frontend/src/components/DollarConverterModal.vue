<template>
  <div v-if="show" class="modal-overlay" @click.self="emitClose">
    <div class="modal-box dollar-converter-modal">
      <!-- Modal Header -->
      <div class="modal-header">
        <div style="display: flex; align-items: center; gap: 12px;">
          <div class="modal-icon-badge">💵</div>
          <div>
            <div class="modal-title">USD / INR Dollar Converter &amp; Rate Desk</div>
            <div class="modal-subtitle">
              Live automated daily exchange rates &amp; bidirectional currency conversion
            </div>
          </div>
        </div>
        <button
          type="button"
          class="modal-close-btn"
          title="Close (Esc)"
          @click="emitClose"
        >
          ✕
        </button>
      </div>

      <!-- Rate Status Banner -->
      <div class="rate-status-banner">
        <div class="rate-main-col">
          <div class="rate-label">Current Exchange Benchmark</div>
          <div class="rate-value-row">
            <span class="rate-primary">$1.00 USD</span>
            <span class="rate-arrow">═</span>
            <span class="rate-inr">₹ {{ dollarState.rate.toFixed(2) }} INR</span>
          </div>
          <div class="rate-inverse">
            1 INR (₹) = ${{ dollarState.inrToUsd.toFixed(6) }} USD
          </div>
        </div>

        <div class="rate-sync-col">
          <div class="sync-info-row">
            <span class="status-indicator-dot" :class="dollarState.status === 'Active' ? 'online' : 'fallback'"></span>
            <span class="sync-status-text">{{ dollarState.status }} API</span>
          </div>
          <div class="sync-date-text">
            <span>📅 Rate Date: <b>{{ dollarState.date || 'Today' }}</b></span>
          </div>
          <div class="sync-source-text" :title="dollarState.source">
            🏦 {{ dollarState.source || 'European Central Bank / Frankfurter' }}
          </div>
          <button
            type="button"
            class="btn btn-sm btn-sync-rate"
            :disabled="dollarState.isLoading"
            @click="onRefreshRate"
          >
            <span :class="{ 'spin-icon': dollarState.isLoading }">🔄</span>
            <span>{{ dollarState.isLoading ? 'Fetching Rate...' : 'Sync Live Rate Now' }}</span>
          </button>
        </div>
      </div>

      <!-- Interactive 2-Way Calculator -->
      <div class="converter-calculator-section">
        <div class="section-title-sm">
          <span>⚡ Interactive Currency Calculator</span>
          <span class="hint-text">Type in either field for instant calculation</span>
        </div>

        <div class="calculator-inputs-grid">
          <!-- USD Input Box -->
          <div class="calc-input-box usd-box">
            <div class="calc-box-header">
              <label>Amount in US Dollars ($ USD)</label>
              <span class="currency-flag">🇺🇸 USD</span>
            </div>
            <div class="calc-input-wrapper">
              <span class="calc-symbol">$</span>
              <input
                ref="usdInputRef"
                v-model.number="usdAmount"
                type="number"
                step="any"
                min="0"
                placeholder="0.00"
                class="calc-input"
                @input="onUsdInput"
              />
            </div>
            <!-- Quick Chips USD -->
            <div class="quick-chips-row">
              <span class="chips-label">Quick:</span>
              <button
                v-for="chip in [50, 100, 500, 1000, 5000]"
                :key="'usd-' + chip"
                type="button"
                class="calc-chip"
                @click="setUsd(chip)"
              >
                ${{ chip }}
              </button>
            </div>
          </div>

          <!-- Mid Swap Indicator -->
          <div class="calc-swap-col">
            <button
              type="button"
              class="calc-swap-btn"
              title="Reverse conversion values"
              @click="swapValues"
            >
              ⇄
            </button>
          </div>

          <!-- INR Input Box -->
          <div class="calc-input-box inr-box">
            <div class="calc-box-header">
              <label>Amount in Indian Rupees (₹ INR)</label>
              <span class="currency-flag">🇮🇳 INR</span>
            </div>
            <div class="calc-input-wrapper">
              <span class="calc-symbol">₹</span>
              <input
                v-model.number="inrAmount"
                type="number"
                step="any"
                min="0"
                placeholder="0.00"
                class="calc-input"
                @input="onInrInput"
              />
            </div>
            <!-- Quick Chips INR -->
            <div class="quick-chips-row">
              <span class="chips-label">Quick:</span>
              <button
                v-for="chip in [5000, 10000, 50000, 100000, 500000]"
                :key="'inr-' + chip"
                type="button"
                class="calc-chip"
                @click="setInr(chip)"
              >
                ₹{{ chip >= 100000 ? (chip / 100000) + 'L' : (chip / 1000) + 'k' }}
              </button>
            </div>
          </div>
        </div>

        <!-- Conversion Breakdown Callout -->
        <div class="calc-breakdown-card">
          <div class="breakdown-text">
            <span>Formula:</span>
            <b>${{ formatNumber(usdAmount || 0) }} USD × ₹{{ dollarState.rate.toFixed(2) }}</b>
            <span>=</span>
            <b class="highlight-inr">₹ {{ formatNumber(inrAmount || 0) }} INR</b>
          </div>
          <div class="breakdown-sub">
            (Auto-synced daily with ERPNext Currency Exchange &amp; Frankfurter ECB rates)
          </div>
        </div>
      </div>

      <!-- Desk View Currency Mode Selector -->
      <div class="currency-selector-section">
        <div class="section-title-sm">
          <span>🌐 Active Brokerage Desk Viewing Currency</span>
        </div>
        <p class="section-desc">
          Choose the default currency representation for commodity rates, vouchers, totals, and registers across Brokerage Desk:
        </p>

        <div class="currency-options-grid">
          <div
            class="currency-option-card"
            :class="{ active: currencyMode === 'INR' }"
            @click="onSelectMode('INR')"
          >
            <div class="option-check">
              <span v-if="currencyMode === 'INR'">✓</span>
            </div>
            <div class="option-icon">🇮🇳</div>
            <div class="option-details">
              <div class="option-title">₹ INR (Indian Rupee)</div>
              <div class="option-desc">Standard domestic market representation (₹ per Qtl / Bag)</div>
            </div>
          </div>

          <div
            class="currency-option-card"
            :class="{ active: currencyMode === 'USD' }"
            @click="onSelectMode('USD')"
          >
            <div class="option-check">
              <span v-if="currencyMode === 'USD'">✓</span>
            </div>
            <div class="option-icon">💵</div>
            <div class="option-details">
              <div class="option-title">$ USD (US Dollar)</div>
              <div class="option-desc">Dollar-wise mode: dynamically converts rates, trade, and brokerage into $ USD</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Modal Footer -->
      <div class="modal-footer">
        <div class="footer-hint">
          <span>💡 Scheduled Task: Rates update automatically every 24 hours.</span>
        </div>
        <div style="display: flex; gap: 8px;">
          <button
            type="button"
            class="btn btn-secondary"
            @click="emitClose"
          >
            Close (Esc)
          </button>
          <button
            type="button"
            class="btn btn-primary"
            @click="emitClose"
          >
            Done
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, nextTick } from 'vue'
import {
  dollarState,
  currencyMode,
  useDollarRate,
  setCurrencyMode
} from '../composables/useDollarRate'

const props = defineProps({
  show: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['close'])

const { fetchDollarRate, toInr, toUsd } = useDollarRate()

const usdInputRef = ref(null)
const usdAmount = ref(100)
const inrAmount = ref(0)

const calculateFromUsd = () => {
  const usd = Number(usdAmount.value) || 0
  inrAmount.value = Number((usd * (dollarState.rate || 94.95)).toFixed(2))
}

const calculateFromInr = () => {
  const inr = Number(inrAmount.value) || 0
  const rate = dollarState.rate || 94.95
  usdAmount.value = Number((inr / rate).toFixed(2))
}

const onUsdInput = () => {
  calculateFromUsd()
}

const onInrInput = () => {
  calculateFromInr()
}

const setUsd = (val) => {
  usdAmount.value = val
  calculateFromUsd()
}

const setInr = (val) => {
  inrAmount.value = val
  calculateFromInr()
}

const swapValues = () => {
  const temp = usdAmount.value
  usdAmount.value = Number((inrAmount.value / (dollarState.rate || 94.95)).toFixed(2))
  calculateFromUsd()
}

const onRefreshRate = async () => {
  await fetchDollarRate(true)
  calculateFromUsd()
}

const onSelectMode = (mode) => {
  setCurrencyMode(mode)
}

const emitClose = () => {
  emit('close')
}

const formatNumber = (val) => {
  const n = Number(val) || 0
  return n.toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
}

watch(
  () => props.show,
  (newVal) => {
    if (newVal) {
      calculateFromUsd()
      nextTick(() => {
        if (usdInputRef.value) {
          usdInputRef.value.focus()
          usdInputRef.value.select()
        }
      })
    }
  }
)

onMounted(() => {
  calculateFromUsd()
})
</script>

<style scoped>
.dollar-converter-modal {
  max-width: 680px;
  width: 95vw;
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 12px;
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.25);
  overflow: hidden;
  animation: modalPop 0.18s cubic-bezier(0.16, 1, 0.3, 1);
}

@keyframes modalPop {
  0% {
    opacity: 0;
    transform: scale(0.96) translateY(8px);
  }
  100% {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

.modal-header {
  padding: 16px 20px;
  background: var(--panel-soft);
  border-bottom: 1px solid var(--line);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.modal-icon-badge {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: #ecfdf5;
  color: #059669;
  font-size: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 2px 6px rgba(16, 185, 129, 0.15);
}

.modal-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--navy);
}

.modal-subtitle {
  font-size: 12px;
  color: var(--muted);
}

.modal-close-btn {
  background: transparent;
  border: none;
  font-size: 18px;
  color: var(--muted);
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
}

.modal-close-btn:hover {
  background: rgba(0, 0, 0, 0.05);
  color: var(--text);
}

/* Rate Banner */
.rate-status-banner {
  padding: 16px 20px;
  background: linear-gradient(135deg, #f0fdf4 0%, #e0f2fe 100%);
  border-bottom: 1px solid var(--line);
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 14px;
}

body.dark-mode .rate-status-banner {
  background: linear-gradient(135deg, #064e3b 0%, #0f172a 100%);
}

.rate-label {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  color: #047857;
  letter-spacing: 0.5px;
  margin-bottom: 4px;
}

.rate-value-row {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  font-weight: 800;
  color: var(--navy);
}

.rate-primary {
  color: #0284c7;
}

.rate-arrow {
  color: var(--muted);
  font-weight: 400;
}

.rate-inr {
  color: #059669;
}

.rate-inverse {
  font-size: 11.5px;
  color: var(--muted);
  margin-top: 3px;
  font-family: var(--font-mono);
}

.rate-sync-col {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
  font-size: 11.5px;
}

.sync-info-row {
  display: flex;
  align-items: center;
  gap: 6px;
}

.status-indicator-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #10b981;
  box-shadow: 0 0 6px #10b981;
}

.status-indicator-dot.fallback {
  background: #f59e0b;
  box-shadow: 0 0 6px #f59e0b;
}

.sync-status-text {
  font-weight: 700;
  color: var(--navy);
}

.sync-date-text {
  color: var(--muted);
}

.sync-source-text {
  color: var(--muted);
  max-width: 240px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.btn-sync-rate {
  margin-top: 4px;
  background: #fff;
  border: 1px solid var(--line);
  color: var(--navy);
  font-weight: 600;
  font-size: 11.5px;
  padding: 4px 10px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  transition: all 0.15s ease;
}

body.dark-mode .btn-sync-rate {
  background: #1e293b;
  color: #fff;
  border-color: #334155;
}

.btn-sync-rate:hover:not(:disabled) {
  border-color: #059669;
  color: #059669;
}

.spin-icon {
  display: inline-block;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* Calculator Section */
.converter-calculator-section {
  padding: 18px 20px;
  border-bottom: 1px solid var(--line);
}

.section-title-sm {
  font-size: 13px;
  font-weight: 700;
  color: var(--navy);
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.hint-text {
  font-size: 11px;
  color: var(--muted);
  font-weight: normal;
}

.calculator-inputs-grid {
  display: flex;
  align-items: center;
  gap: 12px;
}

@media (max-width: 600px) {
  .calculator-inputs-grid {
    flex-direction: column;
  }
}

.calc-input-box {
  flex: 1;
  background: var(--panel-soft);
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 12px;
  transition: border-color 0.15s ease;
}

.calc-input-box:focus-within {
  border-color: var(--blue);
  box-shadow: 0 0 0 2px var(--blue-soft);
}

.calc-box-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.calc-box-header label {
  font-size: 11px;
  font-weight: 700;
  color: var(--muted);
  text-transform: uppercase;
}

.currency-flag {
  font-size: 11px;
  font-weight: 600;
  padding: 1px 6px;
  border-radius: 4px;
  background: rgba(0, 0, 0, 0.05);
  color: var(--navy);
}

.calc-input-wrapper {
  display: flex;
  align-items: center;
  gap: 6px;
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 6px 10px;
}

.calc-symbol {
  font-size: 16px;
  font-weight: 700;
  color: var(--muted);
}

.calc-input {
  width: 100%;
  border: none;
  outline: none;
  background: transparent;
  font-size: 18px;
  font-weight: 700;
  color: var(--text);
  font-family: var(--font-mono);
}

.quick-chips-row {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: 8px;
  flex-wrap: wrap;
}

.chips-label {
  font-size: 10.5px;
  color: var(--muted);
}

.calc-chip {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 4px;
  font-size: 10.5px;
  padding: 2px 6px;
  cursor: pointer;
  color: var(--navy);
  font-weight: 600;
}

.calc-chip:hover {
  border-color: var(--blue);
  color: var(--blue);
}

.calc-swap-col {
  display: flex;
  align-items: center;
  justify-content: center;
}

.calc-swap-btn {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  border: 1px solid var(--line);
  background: var(--panel);
  color: var(--muted);
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.15s ease;
}

.calc-swap-btn:hover {
  background: var(--blue);
  color: #fff;
  border-color: var(--blue);
}

.calc-breakdown-card {
  margin-top: 14px;
  padding: 10px 14px;
  background: var(--panel-soft);
  border: 1px dashed var(--line);
  border-radius: 6px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.breakdown-text {
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 6px;
  color: var(--navy);
}

.highlight-inr {
  color: #059669;
  font-size: 14px;
}

.breakdown-sub {
  font-size: 11px;
  color: var(--muted);
}

/* Currency Mode Selection */
.currency-selector-section {
  padding: 16px 20px;
}

.section-desc {
  font-size: 12px;
  color: var(--muted);
  margin-bottom: 12px;
}

.currency-options-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

@media (max-width: 500px) {
  .currency-options-grid {
    grid-template-columns: 1fr;
  }
}

.currency-option-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border: 2px solid var(--line);
  border-radius: 8px;
  background: var(--panel-soft);
  cursor: pointer;
  transition: all 0.15s ease;
}

.currency-option-card:hover {
  border-color: var(--blue-soft);
}

.currency-option-card.active {
  border-color: var(--blue);
  background: var(--blue-soft);
}

.option-check {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  border: 2px solid var(--muted);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 800;
  color: transparent;
}

.currency-option-card.active .option-check {
  border-color: var(--blue);
  background: var(--blue);
  color: #fff;
}

.option-icon {
  font-size: 22px;
}

.option-title {
  font-size: 13px;
  font-weight: 700;
  color: var(--navy);
}

.option-desc {
  font-size: 11px;
  color: var(--muted);
  margin-top: 2px;
}

/* Footer */
.modal-footer {
  padding: 12px 20px;
  background: var(--panel-soft);
  border-top: 1px solid var(--line);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
}

.footer-hint {
  font-size: 11.5px;
  color: var(--muted);
}
</style>

