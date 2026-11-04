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
          <!-- Row 1: Header Meta & Broker Selection -->
          <div class="form-grid" style="grid-template-columns: 1fr 1fr 2fr; margin-bottom: 16px;">
            <div class="form-group">
              <label>Receipt Date *</label>
              <input
                ref="postingDateInput"
                v-model="form.posting_date"
                type="date"
                required
              />
            </div>

            <div class="form-group">
              <label>Company</label>
              <input type="text" :value="bootState.defaultCompany || 'Default Company'" readonly />
            </div>

            <div class="form-group">
              <label>Select Broker *</label>
              <TypeaheadSelect
                ref="brokerSelectRef"
                v-model="form.broker"
                doctype="Brokers"
                placeholder="Search Broker Name or ID..."
                :for-sales="1"
                @select="onBrokerSelect"
              />
            </div>
          </div>

          <!-- Row 2: Voucher Selection & Quick Outstanding Voucher Cards -->
          <div v-if="form.broker" style="margin-bottom: 18px; background: var(--panel-soft); padding: 14px; border-radius: 6px; border: 1px solid var(--line);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
              <div style="font-size: 13px; font-weight: 800; color: var(--text);">
                <span>🎯 Select Voucher to Apply Collection / Receipt</span>
                <span class="badge badge-green" style="margin-left: 8px; font-size: 11px;">
                  {{ pendingVouchers.length }} Voucher(s) Found
                </span>
              </div>

              <div style="display: flex; gap: 8px; align-items: center;">
                <label style="font-size: 11.5px; color: var(--muted); display: inline-flex; align-items: center; gap: 4px; cursor: pointer; margin: 0;">
                  <input v-model="filterPendingOnly" type="checkbox" @change="loadBrokerVouchers" />
                  <span>Show Pending Dues Only</span>
                </label>
                <button
                  type="button"
                  class="btn btn-secondary btn-sm"
                  style="padding: 2px 8px; font-size: 11px;"
                  @click="loadBrokerVouchers"
                >
                  🔄 Refresh Vouchers
                </button>
              </div>
            </div>

            <!-- Fast Clickable Voucher Selection Cards -->
            <div v-if="pendingVouchers.length > 0" style="display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 10px; max-height: 220px; overflow-y: auto; padding-right: 4px;">
              <div
                v-for="v in pendingVouchers"
                :key="v.voucher_no"
                class="voucher-card"
                :class="{ 'selected': form.voucher_no === v.voucher_no }"
                @click="selectVoucher(v)"
              >
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                  <strong style="color: var(--green); font-family: monospace; font-size: 13px;">{{ v.voucher_no }}</strong>
                  <span
                    class="badge"
                    :class="v.settlement_status === 'Settled' ? 'badge-green' : (v.settlement_status === 'Partially Settled' ? 'badge-amber' : 'badge-purple')"
                    style="font-size: 10px; padding: 2px 6px;"
                  >
                    {{ v.settlement_status }}
                  </span>
                </div>
                <div style="font-size: 11.5px; color: var(--muted); margin-bottom: 4px;">
                  {{ v.posting_date }} | {{ v.item_name || 'Sales Voucher' }}
                </div>
                <div style="display: flex; justify-content: space-between; font-size: 11.5px; border-top: 1px dashed var(--line); padding-top: 4px;">
                  <span>Total: <strong>{{ formatMoney(v.total_amount) }}</strong></span>
                  <span style="color: v.balance_amount > 0 ? 'var(--amber)' : 'var(--green)'; font-weight: 700;">
                    Bal: {{ formatMoney(v.balance_amount) }}
                  </span>
                </div>
              </div>
            </div>

            <div v-else-if="loadingVouchers" style="padding: 16px; text-align: center; color: var(--muted); font-size: 12px;">
              Loading broker vouchers...
            </div>

            <div v-else style="padding: 16px; text-align: center; color: var(--muted); font-size: 12px;">
              No vouchers found for this broker. You can type a voucher ID manually below.
            </div>

            <!-- Manual Voucher ID Input Fallback -->
            <div style="margin-top: 12px; display: flex; gap: 10px; align-items: center;">
              <div style="flex: 1;">
                <label style="font-size: 11px; text-transform: uppercase; font-weight: 700; color: var(--muted); margin-bottom: 2px; display: block;">
                  Selected Voucher ID:
                </label>
                <input
                  v-model="form.voucher_no"
                  type="text"
                  placeholder="e.g. BSE-2026-00052"
                  required
                  style="font-weight: 700; color: var(--green);"
                  @change="onManualVoucherChange"
                />
              </div>

              <div style="width: 200px;">
                <label style="font-size: 11px; text-transform: uppercase; font-weight: 700; color: var(--muted); margin-bottom: 2px; display: block;">
                  Voucher Type:
                </label>
                <select v-model="form.voucher_type" @change="onManualVoucherChange">
                  <option value="Broker Sales Entry">Broker Sales Entry</option>
                  <option value="Broker Purchase Entry">Broker Purchase Entry</option>
                </select>
              </div>
            </div>
          </div>

          <!-- Section 3: Selected Voucher Financial Snapshot & Multi-Entries History -->
          <div v-if="voucherDetails" style="margin-bottom: 18px; border: 1px solid var(--line); border-radius: 6px; padding: 14px; background: var(--panel);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
              <div style="font-weight: 800; font-size: 13px; color: var(--text);">
                📊 Voucher Financial Status &amp; Running Settlement
              </div>
              <button
                type="button"
                class="btn btn-secondary btn-sm"
                style="padding: 2px 8px; font-size: 11px;"
                @click="openLedgerModal"
              >
                👁️ View Complete Multi-Entries Ledger
              </button>
            </div>

            <div class="stats-grid" style="grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 12px;">
              <div class="stat-card" style="border-left: 4px solid var(--blue); background: var(--panel-soft); padding: 10px 14px; border-radius: 6px;">
                <div style="font-size: 11px; text-transform: uppercase; color: var(--muted); font-weight: 700;">Voucher Total Amount</div>
                <div style="font-size: 18px; font-weight: 800; color: var(--text); margin-top: 2px;">
                  {{ formatMoney(voucherDetails.total_amount) }}
                </div>
              </div>

              <div class="stat-card" style="border-left: 4px solid var(--green); background: var(--panel-soft); padding: 10px 14px; border-radius: 6px;">
                <div style="font-size: 11px; text-transform: uppercase; color: var(--green); font-weight: 700;">Already Received Till Now</div>
                <div style="font-size: 18px; font-weight: 800; color: var(--green); margin-top: 2px;">
                  {{ formatMoney(voucherDetails.paid_amount) }}
                </div>
                <div style="font-size: 10.5px; color: var(--muted);">
                  {{ voucherDetails.entries?.length || 0 }} prior collection(s)
                </div>
              </div>

              <div class="stat-card" style="border-left: 4px solid var(--amber); background: var(--panel-soft); padding: 10px 14px; border-radius: 6px;">
                <div style="font-size: 11px; text-transform: uppercase; color: var(--amber); font-weight: 700;">Current Balance Due</div>
                <div style="font-size: 18px; font-weight: 800; color: voucherDetails.balance_amount > 0 ? 'var(--amber)' : 'var(--green)'; margin-top: 2px;">
                  {{ formatMoney(voucherDetails.balance_amount) }}
                </div>
              </div>
            </div>

            <!-- Prior Receipts Mini List -->
            <div v-if="voucherDetails.entries && voucherDetails.entries.length > 0" style="background: var(--panel-soft); border-radius: 6px; padding: 10px; border: 1px dashed var(--line);">
              <div style="font-size: 11.5px; font-weight: 700; color: var(--muted); margin-bottom: 6px;">
                Previous Receipts Recorded Against this Voucher ({{ voucherDetails.entries.length }}):
              </div>
              <div style="display: flex; gap: 8px; flex-wrap: wrap;">
                <div
                  v-for="e in voucherDetails.entries"
                  :key="e.entry_id"
                  style="background: var(--panel); border: 1px solid var(--line); border-radius: 4px; padding: 4px 8px; font-size: 11px; display: inline-flex; gap: 6px; align-items: center;"
                >
                  <strong style="color: var(--green);">{{ e.entry_id }}</strong>
                  <span>{{ e.posting_date }}</span>
                  <span style="color: var(--green); font-weight: 700;">{{ formatMoney(e.amount) }}</span>
                  <span style="color: var(--muted);">({{ e.payment_mode }})</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Section 4: Receipt Details Form -->
          <div style="border: 1px solid var(--line); border-radius: 6px; padding: 16px; margin-bottom: 18px; background: var(--panel-soft);">
            <div style="font-size: 13px; font-weight: 800; color: var(--text); margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center;">
              <span>💵 Collection / Receipt Installment Details</span>
              <button
                v-if="voucherDetails && voucherDetails.balance_amount > 0"
                type="button"
                class="btn btn-sm btn-success"
                style="font-weight: 700; padding: 3px 10px; font-size: 11.5px;"
                @click="receiveFullBalance"
              >
                ⚡ Receive Full Remaining Balance ({{ formatMoney(voucherDetails.balance_amount) }})
              </button>
            </div>

            <div class="form-grid" style="grid-template-columns: repeat(4, 1fr); margin-bottom: 14px;">
              <div class="form-group">
                <label>Received Amount (₹) *</label>
                <input
                  v-model.number="form.amount"
                  type="number"
                  step="0.01"
                  min="0.01"
                  required
                  style="font-size: 16px; font-weight: 800; color: var(--green);"
                  placeholder="0.00"
                />
              </div>

              <div class="form-group">
                <label>Payment Mode *</label>
                <select v-model="form.payment_mode" required>
                  <option value="Bank Transfer">Bank Transfer</option>
                  <option value="Cheque">Cheque</option>
                  <option value="Cash">Cash</option>
                  <option value="RTGS / NEFT">RTGS / NEFT</option>
                  <option value="UPI">UPI</option>
                  <option value="Demand Draft">Demand Draft</option>
                </select>
              </div>

              <div class="form-group">
                <label>Cheque / UTR / Reference No</label>
                <input
                  v-model="form.reference_no"
                  type="text"
                  placeholder="e.g. UTR99881122 / CHQ443322"
                />
              </div>

              <div class="form-group">
                <label>Reference Date</label>
                <input
                  v-model="form.reference_date"
                  type="date"
                />
              </div>
            </div>

            <!-- Live Calculation Preview Card -->
            <div v-if="voucherDetails && form.amount > 0" style="display: flex; gap: 16px; align-items: center; background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 10px 14px;">
              <div style="font-size: 12px; font-weight: 700; color: var(--text);">
                Real-Time Balance Preview:
              </div>
              <div style="font-size: 12px;">
                Total Voucher: <strong>{{ formatMoney(voucherDetails.total_amount) }}</strong>
              </div>
              <div style="color: var(--muted);">➔</div>
              <div style="font-size: 12px; color: var(--green);">
                Total Received After Entry: <strong>{{ formatMoney((voucherDetails.paid_amount || 0) + (form.amount || 0)) }}</strong>
              </div>
              <div style="color: var(--muted);">➔</div>
              <div style="font-size: 12px; font-weight: 800;" :style="{ color: previewRemainingBalance > 0 ? 'var(--amber)' : 'var(--green)' }">
                New Remaining Balance: {{ formatMoney(previewRemainingBalance) }}
                <span v-if="previewRemainingBalance <= 0" style="margin-left: 4px;">✅ (100% Settled)</span>
              </div>
            </div>

            <!-- Remarks -->
            <div class="form-group" style="margin-top: 14px; margin-bottom: 0;">
              <label>Remarks / Notes</label>
              <input
                v-model="form.remarks"
                type="text"
                placeholder="Optional notes or settlement details..."
              />
            </div>
          </div>

          <!-- Bottom Action Buttons -->
          <div style="display: flex; justify-content: space-between; align-items: center; padding-top: 10px; border-top: 1px solid var(--line);">
            <div style="font-size: 12px; color: var(--muted);">
              Press <kbd>Ctrl+S</kbd> or <kbd>Enter</kbd> to save &amp; submit this receipt.
            </div>

            <div style="display: flex; gap: 10px;">
              <button
                type="button"
                class="btn btn-secondary"
                @click="resetForm"
              >
                Reset Form (<kbd style="font-size: 10px;">Esc</kbd>)
              </button>

              <button
                type="submit"
                class="btn btn-success"
                style="padding: 8px 24px; font-size: 14px; font-weight: 800; display: inline-flex; align-items: center; gap: 8px;"
                :disabled="saving || !form.broker || !form.voucher_no || !form.amount"
              >
                <span v-if="saving">⏳ Saving...</span>
                <span v-else>💾 Submit Receipt Entry</span>
              </button>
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
import TypeaheadSelect from '../components/TypeaheadSelect.vue'
import VoucherMultiEntriesModal from '../components/VoucherMultiEntriesModal.vue'

const route = useRoute()
const router = useRouter()
const { getPaymentEntryBootstrap, getVouchersForSettlement, getVoucherPaymentDetails, saveReceiptEntry } = useFrappeApi()
const { currencyMode, toUsd, formatUsd } = useDollarRate()

const saving = ref(false)
const loadingVouchers = ref(false)
const filterPendingOnly = ref(false)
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

const previewRemainingBalance = computed(() => {
  if (!voucherDetails.value) return 0
  const tot = voucherDetails.value.total_amount || 0
  const prior = voucherDetails.value.paid_amount || 0
  const cur = parseFloat(form.amount) || 0
  return Math.max(0, tot - (prior + cur))
})

const onBrokerSelect = (b) => {
  form.broker = b ? (b.id || b.name) : ''
  form.broker_name = b ? (b.label || b.broker_name || b.name) : ''
  form.voucher_no = ''
  voucherDetails.value = null
  if (form.broker) {
    loadBrokerVouchers()
  } else {
    pendingVouchers.value = []
  }
}

const loadBrokerVouchers = async () => {
  if (!form.broker) return
  loadingVouchers.value = true
  try {
    const res = await getVouchersForSettlement({
      broker: form.broker,
      voucher_type: form.voucher_type,
      pending_only: filterPendingOnly.value ? 1 : 0,
      limit: 50,
    })
    pendingVouchers.value = res || []
  } catch (e) {
    console.error('Failed to load broker vouchers:', e)
  } finally {
    loadingVouchers.value = false
  }
}

const selectVoucher = async (v) => {
  form.voucher_no = v.voucher_no || v.name
  form.voucher_type = v.voucher_type || 'Broker Sales Entry'
  await loadVoucherDetails()
  if (voucherDetails.value && voucherDetails.value.balance_amount > 0) {
    form.amount = voucherDetails.value.balance_amount
  }
}

const onManualVoucherChange = async () => {
  if (form.voucher_no) {
    await loadVoucherDetails()
  }
}

const loadVoucherDetails = async () => {
  if (!form.voucher_no) return
  try {
    const res = await getVoucherPaymentDetails(form.voucher_type, form.voucher_no)
    voucherDetails.value = res
    if (res && res.voucher && !form.broker) {
      form.broker = res.voucher.broker
      form.broker_name = res.voucher.broker_name
    }
  } catch (e) {
    console.error('Failed to load voucher details:', e)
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
  form.voucher_no = ''
  form.amount = null
  form.reference_no = ''
  form.reference_date = ''
  form.remarks = ''
  voucherDetails.value = null
}

const promptSubmit = async () => {
  if (!form.broker) {
    showToast('Please select a Broker first.')
    return
  }
  if (!form.voucher_no) {
    showToast('Please select a Voucher to apply receipt against.')
    return
  }
  if (!form.amount || form.amount <= 0) {
    showToast('Please enter a valid Receipt Amount greater than 0.')
    return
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

    showToast(`✅ Receipt ${res.name} submitted successfully!`)

    // Reload voucher details to reflect new balance
    await loadVoucherDetails()
    await loadBrokerVouchers()

    // Reset amount and ref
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

  // Handle prefilled query params
  if (route.query.voucher_no) {
    form.voucher_no = route.query.voucher_no
    if (route.query.voucher_type) form.voucher_type = route.query.voucher_type
    if (route.query.broker) {
      form.broker = route.query.broker
      form.broker_name = route.query.broker_name || route.query.broker
      await loadBrokerVouchers()
    }
    await loadVoucherDetails()
    if (voucherDetails.value && voucherDetails.value.balance_amount > 0) {
      form.amount = voucherDetails.value.balance_amount
    }
  }
})
</script>

<style scoped>
.voucher-card {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 10px 12px;
  cursor: pointer;
  transition: all 0.15s ease;
}
.voucher-card:hover {
  border-color: var(--green);
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
}
.voucher-card.selected {
  border-color: var(--green);
  background: rgba(16, 185, 129, 0.06);
  box-shadow: 0 0 0 2px var(--green);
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
</style>
