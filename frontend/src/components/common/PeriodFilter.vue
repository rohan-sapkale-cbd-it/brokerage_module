<template>
  <div class="period-filter-wrapper" :class="{ 'period-filter-compact': compact }">
    <!-- Row 1: Period Dropdown Selector & Quick Preset Pills -->
    <div class="period-top-bar">
      <!-- Period Preset Dropdown -->
      <div class="period-select-wrap">
        <label class="period-label">
          <span>📅</span>
          <span>Period</span>
        </label>
        <select
          v-model="selectedPeriod"
          class="period-select-control"
          @change="onDropdownSelect"
        >
          <option value="all_time">🌐 All Time (No Date Limits)</option>
          <option value="today">⚡ Today ({{ dynamicLabels.today }})</option>
          <option value="yesterday">⏪ Yesterday</option>
          <option value="this_week">📅 This Week (Mon – Sun)</option>
          <option value="last_7_days">📅 Last 7 Days</option>
          <option value="this_month">📆 This Month ({{ dynamicLabels.thisMonth }})</option>
          <option value="last_month">📆 Last Month ({{ dynamicLabels.lastMonth }})</option>
          <option value="this_quarter">🏛️ This Quarter ({{ dynamicLabels.thisQuarter }})</option>
          <option value="last_30_days">📅 Last 30 Days</option>
          <option value="this_fy">🏢 This Financial Year ({{ dynamicLabels.thisFy }})</option>
          <option value="last_fy">🏢 Previous Financial Year ({{ dynamicLabels.lastFy }})</option>
          <option value="this_year">🗓️ Calendar Year ({{ dynamicLabels.thisYear }})</option>
          <option value="custom">✏️ Custom Date Range...</option>
        </select>
      </div>

      <!-- Quick Preset 1-Click Pills -->
      <div class="period-pills-scroll">
        <button
          type="button"
          class="period-quick-pill"
          :class="{ active: selectedPeriod === 'today' }"
          title="Filter for Today"
          @click="applyPeriod('today')"
        >
          Today
        </button>
        <button
          type="button"
          class="period-quick-pill"
          :class="{ active: selectedPeriod === 'this_week' }"
          title="Filter for This Week"
          @click="applyPeriod('this_week')"
        >
          This Week
        </button>
        <button
          type="button"
          class="period-quick-pill"
          :class="{ active: selectedPeriod === 'this_month' }"
          title="Filter for Current Month"
          @click="applyPeriod('this_month')"
        >
          This Month
        </button>
        <button
          type="button"
          class="period-quick-pill"
          :class="{ active: selectedPeriod === 'this_quarter' }"
          title="Filter for Current Quarter"
          @click="applyPeriod('this_quarter')"
        >
          This Quarter
        </button>
        <button
          type="button"
          class="period-quick-pill"
          :class="{ active: selectedPeriod === 'this_fy' }"
          title="Filter for Current Financial Year"
          @click="applyPeriod('this_fy')"
        >
          {{ dynamicLabels.fyShort }}
        </button>
        <button
          type="button"
          class="period-quick-pill"
          :class="{ active: selectedPeriod === 'all_time' }"
          title="Clear date filter (All Time)"
          @click="applyPeriod('all_time')"
        >
          All
        </button>
      </div>
    </div>

    <!-- Row 2: Date Inputs & Active Indicator -->
    <div class="period-date-inputs">
      <div class="date-field-group">
        <label class="period-label">From Date</label>
        <input
          type="date"
          :value="fromDate"
          class="date-input-control"
          @change="onManualDateChange('from', $event.target.value)"
        />
      </div>

      <div class="date-field-group">
        <label class="period-label">To Date</label>
        <input
          type="date"
          :value="toDate"
          class="date-input-control"
          @change="onManualDateChange('to', $event.target.value)"
        />
      </div>

      <!-- Clear / Reset date badge -->
      <div v-if="fromDate || toDate" class="period-active-badge-wrap">
        <span class="period-active-pill" :title="`Active range: ${fromDate || 'Start'} to ${toDate || 'End'}`">
          <span>🗓️ {{ activeRangeText }}</span>
          <button
            type="button"
            class="clear-range-btn"
            title="Reset to All Time"
            @click="applyPeriod('all_time')"
          >
            ✕
          </button>
        </span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'

const props = defineProps({
  fromDate: {
    type: String,
    default: '',
  },
  toDate: {
    type: String,
    default: '',
  },
  compact: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:fromDate', 'update:toDate', 'change'])

const selectedPeriod = ref('all_time')

// Date format helper (YYYY-MM-DD)
const formatDate = (d) => {
  if (!d || isNaN(d.getTime())) return ''
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

// Compute period dictionary dynamically relative to base working date
const computePeriods = (baseDate = new Date()) => {
  const y = baseDate.getFullYear()
  const m = baseDate.getMonth() // 0-based
  const d = baseDate.getDate()

  const today = formatDate(baseDate)

  // Yesterday
  const yestDate = new Date(baseDate)
  yestDate.setDate(d - 1)
  const yesterday = formatDate(yestDate)

  // This Week (Monday to Sunday)
  const dayOfWeek = baseDate.getDay() // 0 = Sun, 1 = Mon ...
  const diffToMon = baseDate.getDate() - dayOfWeek + (dayOfWeek === 0 ? -6 : 1)
  const monday = new Date(baseDate)
  monday.setDate(diffToMon)
  const sunday = new Date(monday)
  sunday.setDate(monday.getDate() + 6)

  // Last 7 Days
  const past7 = new Date(baseDate)
  past7.setDate(d - 6)

  // This Month
  const firstOfMonth = new Date(y, m, 1)
  const lastOfMonth = new Date(y, m + 1, 0)

  // Last Month
  const firstOfLastMonth = new Date(y, m - 1, 1)
  const lastOfLastMonth = new Date(y, m, 0)

  // This Quarter (Indian Fiscal Quarter)
  let qStart, qEnd, qName
  if (m >= 3 && m <= 5) {
    qStart = new Date(y, 3, 1)
    qEnd = new Date(y, 5, 30)
    qName = 'Q1 (Apr–Jun)'
  } else if (m >= 6 && m <= 8) {
    qStart = new Date(y, 6, 1)
    qEnd = new Date(y, 8, 30)
    qName = 'Q2 (Jul–Sep)'
  } else if (m >= 9 && m <= 11) {
    qStart = new Date(y, 9, 1)
    qEnd = new Date(y, 11, 31)
    qName = 'Q3 (Oct–Dec)'
  } else {
    qStart = new Date(y, 0, 1)
    qEnd = new Date(y, 2, 31)
    qName = 'Q4 (Jan–Mar)'
  }

  // Last 30 Days
  const past30 = new Date(baseDate)
  past30.setDate(d - 29)

  // This Financial Year (India: April 1 to March 31)
  const fyStartYear = m >= 3 ? y : y - 1
  const fyStart = new Date(fyStartYear, 3, 1)
  const fyEnd = new Date(fyStartYear + 1, 2, 31)
  const fyLabel = `FY ${String(fyStartYear).slice(-2)}-${String(fyStartYear + 1).slice(-2)}`

  // Previous Financial Year
  const prevFyStart = new Date(fyStartYear - 1, 3, 1)
  const prevFyEnd = new Date(fyStartYear, 2, 31)
  const prevFyLabel = `FY ${String(fyStartYear - 1).slice(-2)}-${String(fyStartYear).slice(-2)}`

  // Calendar Year
  const calYearStart = new Date(y, 0, 1)
  const calYearEnd = new Date(y, 11, 31)

  return {
    today: { from: today, to: today, label: today },
    yesterday: { from: yesterday, to: yesterday, label: yesterday },
    this_week: { from: formatDate(monday), to: formatDate(sunday), label: `${formatDate(monday)} to ${formatDate(sunday)}` },
    last_7_days: { from: formatDate(past7), to: today, label: 'Past 7 Days' },
    this_month: { from: formatDate(firstOfMonth), to: formatDate(lastOfMonth), label: `${firstOfMonth.toLocaleString('en', { month: 'short' })} ${y}` },
    last_month: { from: formatDate(firstOfLastMonth), to: formatDate(lastOfLastMonth), label: `${firstOfLastMonth.toLocaleString('en', { month: 'short' })}` },
    this_quarter: { from: formatDate(qStart), to: formatDate(qEnd), label: qName },
    last_30_days: { from: formatDate(past30), to: today, label: 'Past 30 Days' },
    this_fy: { from: formatDate(fyStart), to: formatDate(fyEnd), label: fyLabel },
    last_fy: { from: formatDate(prevFyStart), to: formatDate(prevFyEnd), label: prevFyLabel },
    this_year: { from: formatDate(calYearStart), to: formatDate(calYearEnd), label: String(y) },
    all_time: { from: '', to: '', label: 'All Time' },
  }
}

const periods = computed(() => computePeriods())

const dynamicLabels = computed(() => {
  const p = periods.value
  return {
    today: p.today.from,
    thisMonth: p.this_month.label,
    lastMonth: p.last_month.label,
    thisQuarter: p.this_quarter.label,
    thisFy: p.this_fy.label,
    fyShort: p.this_fy.label.replace('Financial Year ', ''),
    lastFy: p.last_fy.label,
    thisYear: p.this_year.label,
  }
})

// Sync period key whenever props fromDate/toDate change externally
const syncPeriodFromProps = () => {
  const f = props.fromDate || ''
  const t = props.toDate || ''

  if (!f && !t) {
    selectedPeriod.value = 'all_time'
    return
  }

  const p = periods.value
  for (const [key, val] of Object.entries(p)) {
    if (key !== 'all_time' && val.from === f && val.to === t) {
      selectedPeriod.value = key
      return
    }
  }

  selectedPeriod.value = 'custom'
}

watch([() => props.fromDate, () => props.toDate], () => {
  syncPeriodFromProps()
})

onMounted(() => {
  syncPeriodFromProps()
})

// Human-friendly active range badge text
const activeRangeText = computed(() => {
  if (!props.fromDate && !props.toDate) return 'All Time'
  if (props.fromDate && props.toDate) {
    if (props.fromDate === props.toDate) return props.fromDate
    return `${props.fromDate} to ${props.toDate}`
  }
  if (props.fromDate) return `From ${props.fromDate}`
  return `Up to ${props.toDate}`
})

// User picked a preset period
const applyPeriod = (key) => {
  selectedPeriod.value = key
  const target = periods.value[key] || { from: '', to: '' }
  emit('update:fromDate', target.from)
  emit('update:toDate', target.to)
  emit('change', {
    fromDate: target.from,
    toDate: target.to,
    periodKey: key,
    label: target.label || key,
  })
}

// User selected an option from the dropdown
const onDropdownSelect = () => {
  if (selectedPeriod.value === 'custom') {
    // Keep current dates or let user type
    return
  }
  applyPeriod(selectedPeriod.value)
}

// User manually changed one of the date inputs
const onManualDateChange = (which, val) => {
  selectedPeriod.value = 'custom'
  const newFrom = which === 'from' ? val : props.fromDate
  const newTo = which === 'to' ? val : props.toDate

  emit('update:fromDate', newFrom)
  emit('update:toDate', newTo)
  emit('change', {
    fromDate: newFrom,
    toDate: newTo,
    periodKey: 'custom',
    label: 'Custom Range',
  })
}
</script>

<style scoped>
.period-filter-wrapper {
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: #ffffff;
  border: 1.5px solid #cbd5e1;
  border-radius: 8px;
  padding: 10px 14px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

.period-top-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.period-select-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 250px;
}

.period-label {
  font-size: 11.5px;
  font-weight: 700;
  color: #334155;
  margin-bottom: 0;
  display: flex;
  align-items: center;
  gap: 4px;
  text-transform: uppercase;
  letter-spacing: 0.3px;
  white-space: nowrap;
}

.period-select-control {
  font-size: 12.5px;
  font-weight: 600;
  color: #0f172a;
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 5px 10px;
  cursor: pointer;
  outline: none;
  transition: all 0.15s ease;
  flex: 1;
}

.period-select-control:focus {
  border-color: #2563eb;
  background: #ffffff;
  box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.15);
}

.period-pills-scroll {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.period-quick-pill {
  font-size: 11px;
  font-weight: 700;
  padding: 4px 10px;
  border-radius: 14px;
  border: 1px solid #cbd5e1;
  background: #f1f5f9;
  color: #475569;
  cursor: pointer;
  transition: all 0.15s ease;
  white-space: nowrap;
}

.period-quick-pill:hover {
  background: #e2e8f0;
  color: #0f172a;
  border-color: #94a3b8;
}

.period-quick-pill.active {
  background: #2563eb;
  color: #ffffff;
  border-color: #1d4ed8;
  box-shadow: 0 1px 2px rgba(37, 99, 235, 0.3);
}

.period-date-inputs {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}

.date-field-group {
  display: flex;
  align-items: center;
  gap: 6px;
}

.date-input-control {
  font-size: 12.5px;
  font-weight: 600;
  color: #0f172a;
  background: #ffffff;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  padding: 4px 8px;
  outline: none;
  transition: all 0.15s ease;
}

.date-input-control:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.15);
}

.period-active-badge-wrap {
  display: flex;
  align-items: center;
}

.period-active-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  color: #1e40af;
  font-size: 11.5px;
  font-weight: 700;
  padding: 3px 8px;
  border-radius: 6px;
}

.clear-range-btn {
  background: transparent;
  border: none;
  color: #64748b;
  cursor: pointer;
  font-size: 12px;
  font-weight: 800;
  padding: 0 2px;
  line-height: 1;
}

.clear-range-btn:hover {
  color: #ef4444;
}

@media (max-width: 768px) {
  .period-top-bar,
  .period-date-inputs {
    flex-direction: column;
    align-items: stretch;
  }

  .period-select-wrap,
  .date-field-group {
    width: 100%;
  }

  .period-select-control,
  .date-input-control {
    width: 100%;
  }
}
</style>

