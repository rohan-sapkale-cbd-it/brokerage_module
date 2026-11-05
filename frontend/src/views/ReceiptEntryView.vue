<template>
  <div id="main-layout">
    <div id="content-area">
      <div class="content-card">
        <!-- Header -->
        <div class="page-header">
          <div>
            <div class="page-title">
              <span>🧾 Broker Receipt Entry</span>
              <span class="badge badge-green">Receipt Inflow</span>
              <span class="badge badge-purple" style="font-size: 11px;">Multi-Entry Installments Supported</span>
            </div>
            <div class="page-subtitle">
              Record trade and brokerage collections against Sales vouchers or Broker receivables. Multi-entry installments track running balance.
            </div>
          </div>

          <!-- Quick Toggle between Receipt & Payment -->
          <div style="display: flex; gap: 8px; align-items: center;">
            <div style="background: var(--panel-soft); padding: 3px; border-radius: 6px; border: 1px solid var(--line); display: inline-flex; gap: 4px;">
              <router-link
                to="/payment"
                class="btn btn-sm"
                style="background: transparent; color: var(--muted); font-weight: 600;"
              >
                💳 Payment (<kbd>F7</kbd>)
              </router-link>
              <button
                type="button"
                class="btn btn-sm"
                style="background: var(--green); color: #fff; font-weight: 700;"
              >
                🧾 Receipt (<kbd style="background: rgba(255,255,255,0.25); color: #fff; border: none;">F6</kbd>)
              </button>
            </div>

            <router-link to="/registers?type=Receipt" class="btn btn-secondary btn-sm">
              📋 Receipt Register (<kbd>R</kbd>)
            </router-link>
          </div>
        </div>

        <form @submit.prevent="promptSubmit">
          <!-- STEP 1: VOUCHER SELECTION -->
          <div v-if="!form.voucher_no" class="voucher-selection-box">
            <div class="selection-header">
              <div>
                <div class="selection-title">
                  <span>🎯 Step 1: Select Sales Voucher to Perform Collection / Receipt</span>
                </div>
                <div class="selection-subtitle">
                  Choose the sales voucher for which collection is being recorded. Broker details and outstanding balance will auto-populate as per that voucher.
                </div>
              </div>
              <div style="display: flex; gap: 8px; align-items: center;">
                <span class="badge badge-green" style="font-size: 11.5px; padding: 4px 10px;">
                  {{ filteredVouchers.length }} Voucher(s) Available
                </span>
                <button
                  type="button"
                  class="btn btn-secondary btn-sm"
                  style="padding: 4px 10px; font-size: 11.5px;"
                  @click="loadVouchers(true)"
                >
                  🔄 Refresh
                </button>
              </div>
            </div>

            <!-- Toolbar: Search & Filters -->
            <div class="voucher-toolbar">
              <div class="search-input-wrap">
                <span class="search-icon">🔍</span>
                <input
                  v-model="voucherSearchQuery"
                  type="text"
                  placeholder="Search sales voucher by ID (e.g. BSE-), broker name, or commodity..."
                  class="search-input"
                />
                <button
                  v-if="voucherSearchQuery"
                  type="button"
                  class="clear-search-btn"
                  @click="voucherSearchQuery = ''"
                >
                  ✕
                </button>
              </div>

              <div class="toolbar-filters">
                <label class="pending-filter-label">
                  <input v-model="filterPendingOnly" type="checkbox" />
                  <span>Show Pending Dues Only ({{ pendingDuesCount }})</span>
                </label>

                <!-- Optional Broker Filter -->
                <div style="min-width: 200px;">
                  <select
                    v-model="brokerFilter"
                    style="font-size: 12.5px; padding: 6px 10px; background: #fff;"
                  >
                    <option value="">All Brokers (Any)</option>
                    <option v-for="b in uniqueBrokers" :key="b.id" :value="b.id">
                      {{ b.label }}
                    </option>
                  </select>
                </div>
              </div>
            </div>

            <!-- Vouchers Grid -->
            <div v-if="loadingVouchers" class="loading-state">
              ⏳ Loading sales vouchers for receipt/collection...
            </div>

            <div v-else-if="filteredVouchers.length === 0" class="empty-state">
              <div style="font-size: 28px; margin-bottom: 6px;">📋</div>
              <div style="font-weight: 700; color: var(--text);">No Sales Vouchers Found Matching Criteria</div>
              <div style="font-size: 12px; color: var(--muted); margin-top: 4px;">
                Try clearing the search query or unchecking "Show Pending Dues Only".
              </div>
            </div>

            <div v-else class="voucher-grid">
              <div
                v-for="v in filteredVouchers"
                :key="v.voucher_no"
                class="voucher-card"
                @click="selectVoucher(v)"
              >
                <div class="card-top-row">
                  <div style="display: flex; align-items: center; gap: 8px;">
                    <span class="voucher-id">{{ v.voucher_no }}</span>
                    <span class="voucher-date">{{ v.posting_date }}</span>
                  </div>
                  <span
                    class="badge"
                    :class="v.settlement_status === 'Settled' ? 'badge-green' : (v.settlement_status === 'Partially Settled' ? 'badge-amber' : 'badge-purple')"
                    style="font-size: 10.5px; padding: 2px 8px; font-weight: 700;"
                  >
                    {{ v.settlement_status }}
                  </span>
                </div>

                <div class="card-broker-row">
                  <span>👤</span>
                  <strong style="color: var(--navy);">{{ v.broker_name || v.broker }}</strong>
                </div>

                <div class="card-item-row">
                  <span>🌾 {{ v.item_name || 'Sales Voucher' }}</span>
                  <span v-if="v.bags">· {{ v.bags }} Bags</span>
                  <span v-if="v.quantity">({{ v.quantity }} Qtl)</span>
                </div>

                <div class="card-financial-row">
                  <div>
                    <div class="financial-label">Grand Total</div>
                    <div class="financial-value">{{ formatMoney(v.total_amount) }}</div>
                  </div>
                  <div style="text-align: right;">
                    <div class="financial-label">Outstanding Due</div>
                    <div
                      class="financial-value"
                      :style="{ color: v.balance_amount > 0 ? '#b45309' : '#15803d', fontWeight: 800 }"
                    >
                      {{ formatMoney(v.balance_amount) }}
                    </div>
                  </div>
                </div>

                <div class="card-action-bar">
                  <span>{{ v.entries_count ? `${v.entries_count} prior receipt(s)` : 'No prior receipts' }}</span>
                  <span class="action-link" style="color: #059669;">Select Voucher ➔</span>
                </div>
              </div>
            </div>

            <!-- Manual Direct Input Fallback -->
            <div class="manual-voucher-fallback">
              <span style="font-size: 12px; color: var(--muted); font-weight: 600;">Or enter Voucher ID directly:</span>
              <input
                v-model="manualVoucherInput"
                type="text"
                placeholder="e.g. BSE-2026-00072"
                style="width: 220px; font-weight: 700; text-transform: uppercase;"
                @keydown.enter.prevent="selectManualVoucher"
              />
              <button
                type="button"
                class="btn btn-secondary btn-sm"
                @click="selectManualVoucher"
              >
                Select Voucher
              </button>
            </div>
          </div>

          <!-- TARGET VOUCHER LOCKED BANNER (Shown when Voucher is Selected) -->
          <div v-else class="active-voucher-banner">
            <div class="banner-header">
              <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
                <div style="font-size: 16px; font-weight: 800; color: #065f46; display: flex; align-items: center; gap: 8px;">
                  <span>🎯 Target Voucher Locked:</span>
                  <span style="font-family: var(--font-mono); font-size: 18px; color: #059669;">{{ form.voucher_no }}</span>
                </div>
                <span
                  class="badge"
                  :class="voucherDetails?.settlement_status === 'Settled' ? 'badge-green' : (voucherDetails?.settlement_status === 'Partially Settled' ? 'badge-amber' : 'badge-purple')"
                  style="font-size: 11px; padding: 3px 10px; font-weight: 700;"
                >
                  {{ voucherDetails?.settlement_status || 'Pending' }}
                </span>
                <span class="badge badge-green" style="font-size: 11px;">
                  Broker Sales Entry
                </span>
              </div>

              <div style="display: flex; gap: 8px; align-items: center;">
                <button
                  type="button"
                  class="btn btn-secondary btn-sm"
                  style="font-weight: 700; background: #fff;"
                  @click="clearSelectedVoucher"
                >
                  🔄 Switch / Pick Different Voucher
                </button>
                <button
                  type="button"
                  class="btn btn-secondary btn-sm"
                  style="font-weight: 700; background: #fff;"
                  @click="openLedgerModal"
                >
                  👁️ Multi-Entries Ledger ({{ voucherDetails?.entries?.length || 0 }})
                </button>
              </div>
            </div>

            <!-- Meta details row -->
            <div class="banner-meta-row">
              <div>
                <span class="meta-label">Broker:</span>
                <strong style="color: #0f172a; margin-left: 6px;">{{ form.broker_name || form.broker }}</strong>
                <span style="color: #64748b; font-size: 11px; margin-left: 4px;">({{ form.broker }})</span>
              </div>
              <div>
                <span class="meta-label">Voucher Date:</span>
                <strong style="color: #0f172a; margin-left: 6px;">{{ voucherDetails?.voucher?.posting_date || form.posting_date }}</strong>
              </div>
              <div>
                <span class="meta-label">Commodity &amp; Packaging:</span>
                <strong style="color: #0f172a; margin-left: 6px;">
                  {{ voucherDetails?.voucher?.item_name || 'Commodity Trade' }}
                  <span v-if="voucherDetails?.voucher?.bags">({{ voucherDetails.voucher.bags }} Bags)</span>
                </strong>
              </div>
            </div>

            <!-- 3 Stat KPI Cards -->
            <div class="banner-stats-grid">
              <div class="stat-card" style="border-left: 4px solid #059669; background: #ffffff;">
                <div class="stat-title">Total Voucher Value</div>
                <div class="stat-amount" style="color: #1e293b;">
                  {{ formatMoney(voucherDetails?.total_amount) }}
                </div>
                <div class="stat-subtitle">Trade + Taxes (Grand Total)</div>
              </div>

              <div class="stat-card" style="border-left: 4px solid #0284c7; background: #ffffff;">
                <div class="stat-title" style="color: #0284c7;">Already Received Till Now</div>
                <div class="stat-amount" style="color: #0284c7;">
                  {{ formatMoney(voucherDetails?.paid_amount) }}
                </div>
                <div class="stat-subtitle">
                  {{ voucherDetails?.entries?.length || 0 }} prior collection(s) recorded
                </div>
              </div>

              <div class="stat-card" style="border-left: 4px solid #d97706; background: #ffffff;">
                <div class="stat-title" style="color: #d97706;">Outstanding Balance Due</div>
                <div
                  class="stat-amount"
                  :style="{ color: (voucherDetails?.balance_amount || 0) > 0 ? '#d97706' : '#059669' }"
                >
                  {{ formatMoney(voucherDetails?.balance_amount) }}
                </div>
                <div class="stat-subtitle">
                  {{ (voucherDetails?.balance_amount || 0) <= 0 ? 'Fully Settled (Collected in full)' : 'Pending Balance to Collect' }}
                </div>
              </div>
            </div>

            <!-- Prior Receipts Chips -->
            <div v-if="voucherDetails?.entries && voucherDetails.entries.length > 0" class="prior-entries-wrap">
              <div style="font-size: 11.5px; font-weight: 700; color: #475569; margin-bottom: 6px;">
                Previous Receipts on this Voucher ({{ voucherDetails.entries.length }}):
              </div>
              <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                <div
                  v-for="e in voucherDetails.entries"
                  :key="e.entry_id"
                  class="prior-entry-chip"
                >
                  <strong style="color: #059669;">{{ e.entry_id }}</strong>
                  <span>{{ e.posting_date }}</span>
                  <strong style="color: #059669;">{{ formatMoney(e.amount) }}</strong>
                  <span style="color: #64748b;">({{ e.payment_mode }})</span>
                </div>
              </div>
            </div>
          </div>

          <!-- STEP 2: RECEIPT EXECUTION FORM (Performs As Per That Voucher) -->
          <div v-if="form.voucher_no" class="payment-execution-card">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; flex-wrap: wrap; gap: 10px;">
              <div style="font-size: 14px; font-weight: 800; color: #0f172a; display: flex; align-items: center; gap: 8px;">
                <span>🧾 Step 2: Receipt / Collection Execution for {{ form.voucher_no }}</span>
              </div>

              <button
                v-if="voucherDetails && voucherDetails.balance_amount > 0"
                type="button"
                class="btn btn-sm btn-success"
                style="font-weight: 700; padding: 5px 14px; font-size: 12px;"
                @click="receiveFullBalance"
              >
                ⚡ Receive Full Remaining Balance ({{ formatMoney(voucherDetails.balance_amount) }})
              </button>
            </div>

            <div class="form-grid" style="grid-template-columns: 1.2fr 1.5fr 1.3fr 1.5fr; gap: 14px; margin-bottom: 14px;">
              <div class="form-group">
                <label style="font-weight: 700; color: #1e293b;">Receipt Date *</label>
                <input
                  ref="postingDateInput"
                  v-model="form.posting_date"
                  type="date"
                  required
                  style="font-size: 13.5px;"
                />
              </div>

              <div class="form-group">
                <label style="font-weight: 700; color: #1e293b;">Receipt Amount (₹) *</label>
                <div style="position: relative; display: flex; align-items: center;">
                  <span style="position: absolute; left: 10px; font-size: 15px; font-weight: 700; color: #059669;">₹</span>
                  <input
                    v-model.number="form.amount"
                    type="number"
                    step="0.01"
                    min="0.01"
                    required
                    style="font-size: 16px; font-weight: 800; color: #059669; padding-left: 26px;"
                    placeholder="0.00"
                  />
                </div>
              </div>

              <div class="form-group">
                <label style="font-weight: 700; color: #1e293b;">Payment Mode *</label>
                <select v-model="form.payment_mode" required style="font-size: 13.5px; font-weight: 600;">
                  <option value="Bank Transfer">Bank Transfer</option>
                  <option value="Cheque">Cheque</option>
                  <option value="Cash">Cash</option>
                  <option value="RTGS / NEFT">RTGS / NEFT</option>
                  <option value="UPI">UPI</option>
                  <option value="Demand Draft">Demand Draft</option>
                </select>
              </div>

              <div class="form-group">
                <label style="font-weight: 700; color: #1e293b;">Cheque / UTR / Ref No</label>
                <input
                  v-model="form.reference_no"
                  type="text"
                  placeholder="e.g. UTR99881122 / CHQ443322"
                  style="font-size: 13.5px;"
                />
              </div>
            </div>

            <div class="form-grid" style="grid-template-columns: 1.5fr 2.5fr; gap: 14px; margin-bottom: 14px;">
              <div class="form-group">
                <label style="font-weight: 700; color: #1e293b;">Reference Date</label>
                <input
                  v-model="form.reference_date"
                  type="date"
                  style="font-size: 13.5px;"
                />
              </div>

              <div class="form-group">
                <label style="font-weight: 700; color: #1e293b;">Remarks / Notes</label>
                <input
                  v-model="form.remarks"
                  type="text"
                  placeholder="Optional collection notes or payment details..."
                  style="font-size: 13.5px;"
                />
              </div>
            </div>

            <!-- Real-Time Balance Preview -->
            <div v-if="voucherDetails && form.amount > 0" class="realtime-preview-card">
              <div style="font-size: 12.5px; font-weight: 800; color: #1e293b;">
                ⚡ Real-Time Balance Preview:
              </div>
              <div style="font-size: 12.5px;">
                Voucher Total: <strong>{{ formatMoney(voucherDetails.total_amount) }}</strong>
              </div>
              <div style="color: #94a3b8;">➔</div>
              <div style="font-size: 12.5px; color: #059669;">
                Collected After This Entry: <strong>{{ formatMoney((voucherDetails.paid_amount || 0) + (form.amount || 0)) }}</strong>
              </div>
              <div style="color: #94a3b8;">➔</div>
              <div
                style="font-size: 13px; font-weight: 800;"
                :style="{ color: previewRemainingBalance > 0 ? '#d97706' : '#059669' }"
              >
                Remaining Balance: {{ formatMoney(previewRemainingBalance) }}
                <span v-if="previewRemainingBalance <= 0" style="margin-left: 6px;">✅ (100% Fully Settled)</span>
              </div>
            </div>

            <!-- Bottom Action Buttons -->
            <div class="form-actions-bar">
              <div style="font-size: 12px; color: var(--muted);">
                Receipt will be performed and recorded strictly for Voucher <strong>{{ form.voucher_no }}</strong>.
              </div>

              <div style="display: flex; gap: 10px;">
                <button
                  type="button"
                  class="btn btn-secondary"
                  @click="resetForm"
                >
                  Clear (<kbd style="font-size: 10px;">Esc</kbd>)
                </button>

                <button
                  type="submit"
                  class="btn btn-primary"
                  style="background: #059669; padding: 9px 28px; font-size: 14px; font-weight: 800; display: inline-flex; align-items: center; gap: 8px;"
                  :disabled="saving || !form.voucher_no || !form.amount"
                >
                  <span v-if="saving">⏳ Submitting Receipt...</span>
                  <span v-else>💾 Submit Receipt Entry ({{ formatMoney(form.amount) }})</span>
                </button>
              </div>
            </div>
          </div>
        </form>
      </div>
    </div>

    <!-- Multi-Entries Ledger Modal Component -->
    <VoucherMultiEntriesModal
      :show="isLedgerModalOpen"
      :voucher-type="form.voucher_type"
      :voucher-no="form.voucher_no"
      @close="isLedgerModalOpen = false"
    />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { bootState, useFrappeApi } from '../composables/useFrappeApi'
import { useDollarRate } from '../composables/useDollarRate'
import { showToast } from '../composables/useKeyboardEngine'
import VoucherMultiEntriesModal from '../components/VoucherMultiEntriesModal.vue'

const route = useRoute()
const router = useRouter()
const { getPaymentEntryBootstrap, getVouchersForSettlement, getVoucherPaymentDetails, saveReceiptEntry } = useFrappeApi()
const { currencyMode, toUsd, formatUsd } = useDollarRate()

const saving = ref(false)
const loadingVouchers = ref(false)
const filterPendingOnly = ref(true)
const voucherSearchQuery = ref('')
const brokerFilter = ref('')
const manualVoucherInput = ref('')
const pendingVouchers = ref([])
const voucherDetails = ref(null)
const isLedgerModalOpen = ref(false)

const form = reactive({
  posting_date: new Date().toISOString().substring(0, 10),
  broker: '',
  broker_name: '',
  voucher_type: 'Broker Sales Entry',
  voucher_no: '',
  amount: null,
  payment_mode: 'Bank Transfer',
  reference_no: '',
  reference_date: '',
  remarks: '',
})

const formatMoney = (val) => {
  const n = parseFloat(val) || 0
  if (currencyMode.value === 'USD') {
    return `$ ${formatUsd(toUsd(n))}`
  }
  return `₹ ${n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

const uniqueBrokers = computed(() => {
  const map = new Map()
  for (const v of pendingVouchers.value) {
    if (v.broker && !map.has(v.broker)) {
      map.set(v.broker, { id: v.broker, label: v.broker_name || v.broker })
    }
  }
  return Array.from(map.values()).sort((a, b) => a.label.localeCompare(b.label))
})

const pendingDuesCount = computed(() => {
  return pendingVouchers.value.filter(v => (v.balance_amount || 0) > 0).length
})

const filteredVouchers = computed(() => {
  let list = pendingVouchers.value

  if (filterPendingOnly.value) {
    list = list.filter(v => (v.balance_amount || 0) > 0)
  }

  if (brokerFilter.value) {
    list = list.filter(v => v.broker === brokerFilter.value)
  }

  if (voucherSearchQuery.value.trim()) {
    const q = voucherSearchQuery.value.toLowerCase().trim()
    list = list.filter(v => {
      const vNo = (v.voucher_no || v.name || '').toLowerCase()
      const bName = (v.broker_name || v.broker || '').toLowerCase()
      const iName = (v.item_name || '').toLowerCase()
      const pDate = (v.posting_date || '').toLowerCase()
      return vNo.includes(q) || bName.includes(q) || iName.includes(q) || pDate.includes(q)
    })
  }

  return list
})

const previewRemainingBalance = computed(() => {
  if (!voucherDetails.value) return 0
  const tot = voucherDetails.value.total_amount || 0
  const prior = voucherDetails.value.paid_amount || 0
  const cur = parseFloat(form.amount) || 0
  return Math.max(0, roundTwo(tot - (prior + cur)))
})

const roundTwo = (n) => Math.round((n + Number.EPSILON) * 100) / 100

const loadVouchers = async (forceRefresh = false) => {
  loadingVouchers.value = true
  try {
    const res = await getVouchersForSettlement({
      voucher_type: 'Broker Sales Entry',
      limit: 100,
    })
    pendingVouchers.value = res || []
    if (forceRefresh) {
      showToast('Sales vouchers refreshed!')
    }
  } catch (e) {
    console.error('Failed to load sales vouchers:', e)
  } finally {
    loadingVouchers.value = false
  }
}

const selectVoucher = async (v) => {
  form.voucher_no = v.voucher_no || v.name
  form.voucher_type = v.voucher_type || 'Broker Sales Entry'
  form.broker = v.broker
  form.broker_name = v.broker_name || v.broker

  await loadVoucherDetails()
  if (voucherDetails.value && voucherDetails.value.balance_amount > 0) {
    form.amount = voucherDetails.value.balance_amount
  }
}

const selectManualVoucher = async () => {
  if (!manualVoucherInput.value.trim()) {
    showToast('Please enter a Voucher ID.')
    return
  }
  form.voucher_no = manualVoucherInput.value.trim()
  form.voucher_type = 'Broker Sales Entry'
  await loadVoucherDetails()
  if (voucherDetails.value) {
    form.broker = voucherDetails.value.voucher?.broker || form.broker
    form.broker_name = voucherDetails.value.voucher?.broker_name || form.broker_name
    if (voucherDetails.value.balance_amount > 0) {
      form.amount = voucherDetails.value.balance_amount
    }
    manualVoucherInput.value = ''
  }
}

const clearSelectedVoucher = () => {
  form.voucher_no = ''
  voucherDetails.value = null
  form.amount = null
}

const loadVoucherDetails = async () => {
  if (!form.voucher_no) return
  try {
    const res = await getVoucherPaymentDetails(form.voucher_type, form.voucher_no)
    voucherDetails.value = res
    if (res && res.voucher) {
      form.broker = res.voucher.broker || form.broker
      form.broker_name = res.voucher.broker_name || form.broker_name
    }
  } catch (e) {
    console.error('Failed to load voucher details:', e)
    showToast(`Error loading voucher details: ${e.message}`)
  }
}

const receiveFullBalance = () => {
  if (voucherDetails.value) {
    form.amount = voucherDetails.value.balance_amount
  }
}

const openLedgerModal = () => {
  if (form.voucher_no) {
    isLedgerModalOpen.value = true
  }
}

const resetForm = () => {
  clearSelectedVoucher()
  form.amount = null
  form.reference_no = ''
  form.reference_date = ''
  form.remarks = ''
}

const promptSubmit = async () => {
  if (!form.voucher_no) {
    showToast('Please select a Sales Voucher first.')
    return
  }
  if (!form.amount || form.amount <= 0) {
    showToast('Please enter a valid Receipt Amount greater than 0.')
    return
  }
  if (voucherDetails.value && voucherDetails.value.balance_amount !== undefined) {
    if (roundTwo(form.amount) > roundTwo(voucherDetails.value.balance_amount) + 0.01) {
      showToast(`Receipt amount (${formatMoney(form.amount)}) cannot exceed current balance (${formatMoney(voucherDetails.value.balance_amount)}).`)
      return
    }
  }

  saving.value = true
  try {
    const res = await saveReceiptEntry({
      posting_date: form.posting_date,
      broker: form.broker,
      broker_name: form.broker_name,
      voucher_type: form.voucher_type,
      voucher_no: form.voucher_no,
      payment_mode: form.payment_mode,
      reference_no: form.reference_no,
      reference_date: form.reference_date || undefined,
      amount: form.amount,
      remarks: form.remarks,
    })

    showToast(`✅ Receipt ${res.name} of ${formatMoney(form.amount)} submitted successfully!`)

    // Reload voucher details to reflect new running balance
    await loadVoucherDetails()
    await loadVouchers()

    // Update form amount to new remaining balance or null if cleared
    form.amount = voucherDetails.value?.balance_amount > 0 ? voucherDetails.value.balance_amount : null
    form.reference_no = ''
    form.remarks = ''
  } catch (e) {
    showToast('Error saving receipt: ' + e.message)
    console.error(e)
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  try {
    const boot = await getPaymentEntryBootstrap()
    if (boot && boot.posting_date) {
      form.posting_date = boot.posting_date
    }
  } catch (e) {
    console.error(e)
  }

  await loadVouchers()

  // Handle prefilled query params if opened from register or ledger
  if (route.query.voucher_no) {
    form.voucher_no = route.query.voucher_no
    if (route.query.voucher_type) form.voucher_type = route.query.voucher_type
    if (route.query.broker) {
      form.broker = route.query.broker
      form.broker_name = route.query.broker_name || route.query.broker
    }
    await loadVoucherDetails()
    if (voucherDetails.value && voucherDetails.value.balance_amount > 0) {
      form.amount = voucherDetails.value.balance_amount
    }
  }
})
</script>

<style scoped>
.voucher-selection-box {
  background: var(--panel-soft);
  border: 1.5px solid #a7f3d0;
  border-radius: 8px;
  padding: 16px 20px;
  margin-bottom: 20px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04);
}

.selection-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 14px;
  flex-wrap: wrap;
  gap: 10px;
}

.selection-title {
  font-size: 15px;
  font-weight: 800;
  color: #065f46;
  display: flex;
  align-items: center;
  gap: 6px;
}

.selection-subtitle {
  font-size: 12px;
  color: #64748b;
  margin-top: 2px;
}

.voucher-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
  flex-wrap: wrap;
  background: #ffffff;
  padding: 10px 14px;
  border-radius: 6px;
  border: 1px solid var(--border);
}

.search-input-wrap {
  flex: 1;
  min-width: 260px;
  position: relative;
  display: flex;
  align-items: center;
}

.search-icon {
  position: absolute;
  left: 10px;
  font-size: 13px;
  color: #94a3b8;
  pointer-events: none;
}

.search-input {
  width: 100%;
  padding: 7px 28px 7px 32px;
  font-size: 13px;
  border: 1px solid var(--line);
  border-radius: 6px;
}

.clear-search-btn {
  position: absolute;
  right: 8px;
  background: transparent;
  border: none;
  color: #94a3b8;
  cursor: pointer;
  font-size: 11px;
}

.toolbar-filters {
  display: flex;
  gap: 14px;
  align-items: center;
  flex-wrap: wrap;
}

.pending-filter-label {
  font-size: 12px;
  font-weight: 700;
  color: #334155;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  margin: 0;
}

.voucher-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(290px, 1fr));
  gap: 12px;
  max-height: 380px;
  overflow-y: auto;
  padding-right: 4px;
  margin-bottom: 14px;
}

.voucher-card {
  background: #ffffff;
  border: 1.5px solid #cbd5e1;
  border-radius: 8px;
  padding: 12px 14px;
  cursor: pointer;
  transition: all 0.15s ease;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.voucher-card:hover {
  border-color: #059669;
  transform: translateY(-1px);
  box-shadow: 0 4px 10px rgba(5, 150, 105, 0.12);
}

.card-top-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.voucher-id {
  font-family: var(--font-mono);
  font-size: 13px;
  font-weight: 800;
  color: #059669;
}

.voucher-date {
  font-size: 11px;
  color: #64748b;
}

.card-broker-row {
  font-size: 12.5px;
  display: flex;
  align-items: center;
  gap: 5px;
}

.card-item-row {
  font-size: 11.5px;
  color: #64748b;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-financial-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  border-top: 1px dashed var(--line);
  padding-top: 6px;
  margin-top: 2px;
}

.financial-label {
  font-size: 10px;
  text-transform: uppercase;
  color: #64748b;
  font-weight: 700;
}

.financial-value {
  font-size: 13px;
  font-weight: 700;
}

.card-action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 11px;
  color: #64748b;
  border-top: 1px solid #f1f5f9;
  padding-top: 6px;
  margin-top: 2px;
}

.action-link {
  color: #059669;
  font-weight: 700;
}

.manual-voucher-fallback {
  display: flex;
  gap: 8px;
  align-items: center;
  padding: 8px 12px;
  background: #ffffff;
  border-radius: 6px;
  border: 1px dashed var(--line);
  flex-wrap: wrap;
}

.active-voucher-banner {
  background: #ecfdf5;
  border: 2px solid #10b981;
  border-radius: 10px;
  padding: 16px 20px;
  margin-bottom: 20px;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.08);
}

.banner-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  flex-wrap: wrap;
  gap: 10px;
}

.banner-meta-row {
  display: flex;
  gap: 22px;
  align-items: center;
  font-size: 12.5px;
  background: rgba(255, 255, 255, 0.7);
  padding: 8px 14px;
  border-radius: 6px;
  margin-bottom: 14px;
  flex-wrap: wrap;
}

.meta-label {
  color: #64748b;
  font-weight: 700;
}

.banner-stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 12px;
}

.stat-card {
  padding: 12px 16px;
  border-radius: 8px;
  border: 1px solid var(--border);
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}

.stat-title {
  font-size: 11px;
  text-transform: uppercase;
  font-weight: 700;
  color: #64748b;
}

.stat-amount {
  font-size: 20px;
  font-weight: 800;
  margin: 3px 0 2px 0;
}

.stat-subtitle {
  font-size: 11px;
  color: #64748b;
}

.prior-entries-wrap {
  background: #ffffff;
  border-radius: 6px;
  padding: 10px 14px;
  border: 1px dashed #a7f3d0;
}

.prior-entry-chip {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 4px;
  padding: 4px 10px;
  font-size: 11.5px;
  display: inline-flex;
  gap: 6px;
  align-items: center;
}

.payment-execution-card {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 18px 22px;
  margin-bottom: 20px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.04);
}

.realtime-preview-card {
  display: flex;
  gap: 16px;
  align-items: center;
  background: #f8fafc;
  border: 1.5px solid #cbd5e1;
  border-radius: 6px;
  padding: 12px 16px;
  margin-bottom: 14px;
  flex-wrap: wrap;
}

.form-actions-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 14px;
  border-top: 1px solid var(--line);
  flex-wrap: wrap;
  gap: 10px;
}

.loading-state,
.empty-state {
  padding: 32px 16px;
  text-align: center;
  background: #ffffff;
  border-radius: 6px;
  border: 1px dashed #cbd5e1;
  color: var(--muted);
  margin-bottom: 14px;
}

.badge-green {
  background: #dcfce7;
  color: #15803d;
}
.badge-blue {
  background: #dbeafe;
  color: #1d4ed8;
}
.badge-amber {
  background: #fef3c7;
  color: #b45309;
}
.badge-purple {
  background: #f3e8ff;
  color: #7e22ce;
}

@media (max-width: 768px) {
  .banner-stats-grid {
    grid-template-columns: 1fr;
  }
  .payment-execution-card .form-grid {
    grid-template-columns: 1fr 1fr !important;
  }
}
</style>
