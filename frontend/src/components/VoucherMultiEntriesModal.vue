<template>
  <div v-if="show" class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-box modal-lg" style="max-width: 900px; width: 95%;">
      <!-- Header -->
      <div class="modal-header" style="display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 1px solid var(--line); padding-bottom: 12px; margin-bottom: 16px;">
        <div>
          <div style="display: flex; align-items: center; gap: 8px;">
            <span style="font-size: 18px; font-weight: 800; color: var(--text);">
              📑 Voucher Multi-Entries Ledger
            </span>
            <span
              class="badge"
              :class="voucherData?.voucher?.voucher_type === 'Broker Sales Entry' ? 'badge-green' : 'badge-blue'"
            >
              {{ voucherData?.voucher?.voucher_type === 'Broker Sales Entry' ? 'Sales Voucher' : 'Purchase Voucher' }}
            </span>
            <span
              class="badge"
              :class="voucherData?.settlement_status === 'Settled' ? 'badge-green' : (voucherData?.settlement_status === 'Partially Settled' ? 'badge-amber' : 'badge-purple')"
            >
              {{ voucherData?.settlement_status || 'Pending' }}
            </span>
          </div>
          <div style="font-size: 12.5px; color: var(--muted); margin-top: 4px;">
            Voucher No: <strong style="color: var(--text);">{{ voucherNo }}</strong> |
            Date: <strong>{{ voucherData?.voucher?.posting_date || '—' }}</strong> |
            Broker: <strong style="color: var(--blue);">{{ voucherData?.voucher?.broker_name || voucherData?.voucher?.broker || '—' }}</strong>
          </div>
        </div>
        <button
          type="button"
          class="btn btn-secondary btn-sm"
          style="padding: 4px 10px; font-weight: 700;"
          @click="$emit('close')"
        >
          ✕ Close (<kbd style="font-size: 10px;">Esc</kbd>)
        </button>
      </div>

      <!-- Loading State -->
      <div v-if="loading" style="padding: 40px; text-align: center; color: var(--muted);">
        <span style="font-size: 24px; display: block; margin-bottom: 8px;">⏳</span>
        <span>Loading voucher settlement ledger...</span>
      </div>

      <div v-else-if="voucherData">
        <!-- 3 Core Financial KPI Summary Cards -->
        <div class="stats-grid" style="grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 18px;">
          <div class="stat-card" style="border-left: 4px solid var(--blue); background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
            <div style="font-size: 11px; text-transform: uppercase; color: var(--muted); font-weight: 700; letter-spacing: 0.5px;">
              Total Voucher Amount
            </div>
            <div style="font-size: 20px; font-weight: 800; color: var(--text); margin-top: 4px;">
              {{ formatMoney(voucherData.total_amount) }}
            </div>
            <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
              Trade + Taxes (Grand Total)
            </div>
          </div>

          <div class="stat-card" style="border-left: 4px solid var(--green); background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
            <div style="font-size: 11px; text-transform: uppercase; color: var(--green); font-weight: 700; letter-spacing: 0.5px;">
              Total Paid / Settled Amount
            </div>
            <div style="font-size: 20px; font-weight: 800; color: var(--green); margin-top: 4px;">
              {{ formatMoney(voucherData.paid_amount) }}
            </div>
            <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
              {{ voucherData.entries?.length || 0 }} multi-entry installment(s) recorded
            </div>
          </div>

          <div class="stat-card" style="border-left: 4px solid var(--amber); background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
            <div style="font-size: 11px; text-transform: uppercase; color: var(--amber); font-weight: 700; letter-spacing: 0.5px;">
              Remaining Balance Amount
            </div>
            <div style="font-size: 20px; font-weight: 800; color: voucherData.balance_amount > 0 ? 'var(--amber)' : 'var(--green)'; margin-top: 4px;">
              {{ formatMoney(voucherData.balance_amount) }}
            </div>
            <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
              {{ voucherData.balance_amount > 0 ? 'Outstanding due balance' : '✅ 100% Fully settled' }}
            </div>
          </div>
        </div>

        <!-- Settlement Progress Bar -->
        <div style="margin-bottom: 20px; background: var(--panel-soft); padding: 10px 14px; border-radius: 6px; border: 1px solid var(--line);">
          <div style="display: flex; justify-content: space-between; font-size: 11.5px; margin-bottom: 6px;">
            <span style="font-weight: 700; color: var(--text);">Settlement Progress</span>
            <span style="font-weight: 800; color: settlementPercent >= 100 ? 'var(--green)' : 'var(--blue)';">
              {{ settlementPercent.toFixed(1) }}% Completed
            </span>
          </div>
          <div style="width: 100%; height: 8px; background: var(--line); border-radius: 4px; overflow: hidden;">
            <div
              style="height: 100%; transition: width 0.3s ease;"
              :style="{
                width: `${Math.min(100, settlementPercent)}%`,
                background: settlementPercent >= 100 ? 'var(--green)' : 'var(--blue)'
              }"
            ></div>
          </div>
        </div>

        <!-- Multi-Entries History Table -->
        <div style="margin-bottom: 16px;">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <div style="font-size: 13px; font-weight: 800; color: var(--text); display: flex; align-items: center; gap: 6px;">
              <span>📜 Multi-Entry Payment &amp; Receipt Records</span>
              <span class="badge badge-blue" style="font-size: 10.5px;">
                {{ voucherData.entries?.length || 0 }} Entries
              </span>
            </div>
          </div>

          <div v-if="voucherData.entries && voucherData.entries.length > 0" class="table-responsive" style="max-height: 280px; overflow-y: auto; border: 1px solid var(--line); border-radius: 6px;">
            <table class="data-table" style="width: 100%; font-size: 12px; margin: 0;">
              <thead>
                <tr>
                  <th style="width: 38px; text-align: center;">#</th>
                  <th>Date</th>
                  <th>Entry ID</th>
                  <th>Type</th>
                  <th>Payment Mode &amp; Ref No</th>
                  <th style="text-align: right;">Amount Paid (₹)</th>
                  <th style="text-align: right;">Total Paid After</th>
                  <th style="text-align: right;">Remaining Balance</th>
                  <th style="text-align: center;">Status</th>
                  <th>Remarks</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(entry, idx) in voucherData.entries" :key="entry.entry_id">
                  <td style="text-align: center; color: var(--muted); font-weight: 600;">{{ idx + 1 }}</td>
                  <td style="white-space: nowrap; font-weight: 600;">{{ entry.posting_date }}</td>
                  <td>
                    <span style="font-family: monospace; font-weight: 700; color: var(--blue);">
                      {{ entry.entry_id }}
                    </span>
                  </td>
                  <td>
                    <span
                      class="badge"
                      :class="entry.entry_type === 'Payment' ? 'badge-blue' : 'badge-green'"
                      style="font-size: 10px; padding: 2px 6px;"
                    >
                      {{ entry.entry_type === 'Payment' ? '💳 Payment' : '🧾 Receipt' }}
                    </span>
                  </td>
                  <td>
                    <span style="font-weight: 600;">{{ entry.payment_mode || 'Bank Transfer' }}</span>
                    <span v-if="entry.reference_no" style="color: var(--muted); font-size: 11px; display: block;">
                      Ref: {{ entry.reference_no }}
                    </span>
                  </td>
                  <td style="text-align: right; font-weight: 800; color: var(--green);">
                    {{ formatMoney(entry.amount) }}
                  </td>
                  <td style="text-align: right; font-weight: 600; color: var(--text);">
                    {{ formatMoney(entry.running_paid || entry.total_paid_after) }}
                  </td>
                  <td style="text-align: right; font-weight: 700;" :style="{ color: entry.running_balance > 0 ? 'var(--amber)' : 'var(--green)' }">
                    {{ formatMoney(entry.running_balance !== undefined ? entry.running_balance : entry.balance_amount) }}
                  </td>
                  <td style="text-align: center;">
                    <span
                      class="badge"
                      :class="entry.status === 'Submitted' ? 'badge-green' : (entry.status === 'Cancelled' ? 'badge-red' : 'badge-amber')"
                      style="font-size: 10px; padding: 2px 6px;"
                    >
                      {{ entry.status }}
                    </span>
                  </td>
                  <td style="max-width: 140px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: var(--muted); font-size: 11px;" :title="entry.remarks">
                    {{ entry.remarks || '—' }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <div v-else style="padding: 24px; text-align: center; background: var(--panel-soft); border-radius: 6px; border: 1px dashed var(--line); color: var(--muted);">
            <div style="font-size: 20px; margin-bottom: 4px;">📭</div>
            <div style="font-weight: 600;">No payment or receipt entries recorded against this voucher yet.</div>
            <div style="font-size: 11.5px; margin-top: 4px;">Click the button below to record the first installment.</div>
          </div>
        </div>

        <!-- Footer Actions -->
        <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--line); padding-top: 14px;">
          <div style="font-size: 11.5px; color: var(--muted);">
            Voucher Grand Total: <strong>{{ formatMoney(voucherData.total_amount) }}</strong> |
            Outstanding: <strong style="color: var(--amber);">{{ formatMoney(voucherData.balance_amount) }}</strong>
          </div>

          <div style="display: flex; gap: 8px;">
            <button
              v-if="voucherData.balance_amount > 0 && (voucherType === 'Broker Purchase Entry' || !voucherType)"
              type="button"
              class="btn btn-primary btn-sm"
              style="font-weight: 700; display: inline-flex; align-items: center; gap: 6px;"
              @click="onRecordPayment"
            >
              <span>💳 Record Payment Installment</span>
            </button>

            <button
              v-if="voucherData.balance_amount > 0 && voucherType === 'Broker Sales Entry'"
              type="button"
              class="btn btn-success btn-sm"
              style="font-weight: 700; display: inline-flex; align-items: center; gap: 6px;"
              @click="onRecordReceipt"
            >
              <span>🧾 Record Receipt Installment</span>
            </button>

            <button
              type="button"
              class="btn btn-secondary btn-sm"
              @click="$emit('close')"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useFrappeApi } from '../composables/useFrappeApi'
import { useDollarRate } from '../composables/useDollarRate'

const props = defineProps({
  show: { type: Boolean, default: false },
  voucherType: { type: String, default: 'Broker Purchase Entry' },
  voucherNo: { type: String, default: '' },
})

const emit = defineEmits(['close', 'recordPayment', 'recordReceipt'])

const router = useRouter()
const { getVoucherPaymentDetails } = useFrappeApi()
const { currencyMode, toUsd, formatUsd } = useDollarRate()

const loading = ref(false)
const voucherData = ref(null)

const settlementPercent = computed(() => {
  if (!voucherData.value || !voucherData.value.total_amount) return 0
  const tot = voucherData.value.total_amount
  const paid = voucherData.value.paid_amount || 0
  return Math.min(100, (paid / tot) * 100)
})

const formatMoney = (val) => {
  const n = parseFloat(val) || 0
  if (currencyMode.value === 'USD') {
    return `$ ${formatUsd(toUsd(n))}`
  }
  return `₹ ${n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

const loadData = async () => {
  if (!props.voucherNo) return
  loading.value = true
  try {
    const res = await getVoucherPaymentDetails(props.voucherType, props.voucherNo)
    voucherData.value = res
  } catch (e) {
    console.error('Failed to load voucher payment details:', e)
  } finally {
    loading.value = false
  }
}

const onRecordPayment = () => {
  emit('close')
  router.push({
    path: '/payment',
    query: {
      voucher_type: props.voucherType,
      voucher_no: props.voucherNo,
      broker: voucherData.value?.voucher?.broker || '',
      broker_name: voucherData.value?.voucher?.broker_name || '',
    }
  })
}

const onRecordReceipt = () => {
  emit('close')
  router.push({
    path: '/receipt',
    query: {
      voucher_type: props.voucherType,
      voucher_no: props.voucherNo,
      broker: voucherData.value?.voucher?.broker || '',
      broker_name: voucherData.value?.voucher?.broker_name || '',
    }
  })
}

watch(
  () => [props.show, props.voucherNo, props.voucherType],
  ([show, vNo]) => {
    if (show && vNo) {
      loadData()
    } else {
      voucherData.value = null
    }
  },
  { immediate: true }
)
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.65);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  backdrop-filter: blur(2px);
}
.modal-box {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 20px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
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
.badge-red {
  background: #fee2e2;
  color: #b91c1c;
}
.badge-purple {
  background: #f3e8ff;
  color: #7e22ce;
}
</style>
