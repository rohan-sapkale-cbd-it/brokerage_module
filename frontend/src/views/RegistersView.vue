<template>
  <div id="main-layout">
    <div id="content-area">
      <div class="content-card">
        <!-- Page Header with 3 Core Register Tabs -->
        <div class="page-header">
          <div>
            <div class="page-title">
              <span>📋 Trade &amp; Brokerage Audit Registers</span>
              <span
                class="badge"
                :class="currentType === 'Purchase' ? 'badge-blue' : ((currentType === 'Sell' || currentType === 'Sales') ? 'badge-green' : (currentType === 'Payment' ? 'badge-blue' : (currentType === 'Receipt' ? 'badge-green' : (currentType === 'ItemWise' ? 'badge-purple' : 'badge-amber'))))"
              >
                {{
                  currentType === 'Payment'
                    ? 'Payment Register'
                    : (currentType === 'Receipt'
                      ? 'Receipt Register'
                      : (currentType === 'SalesOutstanding'
                        ? 'Sales Outstanding Register'
                        : (currentType === 'ItemWise'
                          ? 'Item-Wise Register'
                          : ((currentType === 'Sell' || currentType === 'Sales') ? 'Sales Register' : 'Purchase Register'))))
                }}
              </span>
            </div>
            <div class="page-subtitle">
              {{
                currentType === 'Payment'
                  ? 'Audit all trade & brokerage payments made against purchase vouchers, tracking total amount, paid installments, and remaining balance.'
                  : (currentType === 'Receipt'
                    ? 'Audit all trade & brokerage collections received against sales vouchers, tracking total amount, received installments, and remaining balance.'
                    : (currentType === 'SalesOutstanding'
                      ? 'Audit pending sales trade collections, broker commission outstandings, and ageing dues.'
                      : (currentType === 'ItemWise'
                        ? 'Audit commodity and item-wise trading volumes, net quintals, and total brokerage earnings.'
                        : 'View all booked ' + ((currentType === 'Sell' || currentType === 'Sales') ? 'Sales' : currentType) + ' entries with exact brokerage calculations and source audit.')))
              }}
            </div>
          </div>

          <!-- Register Mode Tabs -->
          <div class="register-tabs-group">
            <button
              type="button"
              class="btn btn-sm"
              :class="currentType === 'Purchase' ? 'btn-primary' : 'btn-secondary'"
              @click="switchType('Purchase')"
            >
              🛒 Purchase Register (<kbd style="font-size: 10px;">P</kbd>)
            </button>
            <button
              type="button"
              class="btn btn-sm"
              :class="currentType === 'Sell' ? 'btn-success' : 'btn-secondary'"
              @click="switchType('Sell')"
            >
              🏷️ Sales Register (<kbd style="font-size: 10px;">S</kbd>)
            </button>
            <button
              type="button"
              class="btn btn-sm"
              :class="currentType === 'Payment' ? 'btn-primary' : 'btn-secondary'"
              style="border-color: #3b82f6;"
              @click="switchType('Payment')"
            >
              💳 Payment Register (<kbd style="font-size: 10px; background: #eff6ff; color: #2563eb;">M</kbd>)
            </button>
            <button
              type="button"
              class="btn btn-sm"
              :class="currentType === 'Receipt' ? 'btn-success' : 'btn-secondary'"
              style="border-color: #10b981;"
              @click="switchType('Receipt')"
            >
              🧾 Receipt Register (<kbd style="font-size: 10px; background: #ecfdf5; color: #059669;">R</kbd>)
            </button>
            <button
              type="button"
              class="btn btn-sm"
              :class="currentType === 'ItemWise' ? 'btn-primary' : 'btn-secondary'"
              style="border-color: #8b5cf6;"
              @click="switchType('ItemWise')"
            >
              📦 Item-Wise Register (<kbd style="font-size: 10px; background: #f5f3ff; color: #7c3aed;">I</kbd>)
            </button>
            <button
              type="button"
              class="btn btn-sm"
              :class="currentType === 'SalesOutstanding' ? 'btn-primary' : 'btn-secondary'"
              style="border-color: var(--amber);"
              @click="switchType('SalesOutstanding')"
            >
              ⚠️ Sales Outstanding Register (<kbd style="font-size: 10px; background: #fff8eb; color: var(--amber);">O</kbd>)
            </button>
          </div>
        </div>

        <!-- ======================================================== -->
        <!-- VIEW 1 & 2: STANDARD PURCHASE / SALES REGISTERS          -->
        <!-- ======================================================== -->
        <template v-if="currentType === 'Purchase' || currentType === 'Sell' || currentType === 'Sales'">
          <!-- View Mode and Action Bar -->
          <div class="register-subnav-bar">
            <div class="view-mode-pills">
              <button
                type="button"
                class="btn btn-sm"
                :class="registerViewMode === 'detailed' ? 'btn-primary' : 'btn-secondary'"
                @click="registerViewMode = 'detailed'"
              >
                📑 Detailed Item Register (Broker Grouped)
              </button>
              <button
                type="button"
                class="btn btn-sm"
                :class="registerViewMode === 'voucher_summary' ? 'btn-primary' : 'btn-secondary'"
                @click="registerViewMode = 'voucher_summary'"
              >
                🧾 Voucher Consolidated Summary
              </button>
            </div>

            <div class="register-top-actions">
              <!-- Dollar / Rupee Currency Selector -->
              <div class="register-currency-toggle" title="Switch Register Currency View (USD / INR)">
                <span class="curr-toggle-label">Currency:</span>
                <div class="curr-pill-box">
                  <button
                    type="button"
                    class="btn btn-sm curr-select-btn"
                    :class="currencyMode === 'INR' ? 'btn-primary' : 'btn-secondary'"
                    @click="setCurrencyMode('INR')"
                  >
                    ₹ INR
                  </button>
                  <button
                    type="button"
                    class="btn btn-sm curr-select-btn"
                    :class="currencyMode === 'USD' ? 'btn-primary' : 'btn-secondary'"
                    @click="setCurrencyMode('USD')"
                  >
                    $ USD (Rate: ₹{{ dollarState.rate.toFixed(2) }})
                  </button>
                </div>
              </div>

              <button
                type="button"
                class="btn btn-sm btn-success"
                style="font-weight: 700; display: inline-flex; align-items: center; gap: 6px;"
                @click="exportRegisterCSV"
              >
                <span>📥 Export CSV</span>
              </button>
              <button
                type="button"
                class="btn btn-sm btn-secondary"
                @click="loadData"
                title="Reload Entries"
              >
                🔄 Refresh
              </button>
            </div>
          </div>

          <!-- Filter Bar with Period-Wise Selector -->
          <div class="register-filter-bar">
            <!-- Period-Wise Date Filter Component -->
            <div style="flex: 1 1 100%; margin-bottom: 6px;">
              <PeriodFilter
                :from-date="filters.from_date"
                :to-date="filters.to_date"
                @change="onPeriodChangePurchaseSales"
              />
            </div>

            <div class="form-group filter-broker">
              <label>Filter by Broker</label>
              <TypeaheadSelect
                v-model="filters.broker"
                :label="filters.broker_name"
                placeholder="All Brokers..."
                :fetch-fn="searchBrokers"
                @change="onBrokerFilter"
              />
            </div>

            <div class="form-group filter-search" style="flex: 2 1 220px; min-width: 200px;">
              <label>Instant Search</label>
              <input
                v-model="searchQuery"
                type="text"
                placeholder="Filter by Inv, Ref, Party, Broker, Item..."
              />
            </div>

            <div class="filter-actions" style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
              <label class="sync-period-toggle" title="Automatically apply this period when switching between Purchase, Sales, Payment, Receipt, and Item registers">
                <input v-model="syncPeriodAcrossTabs" type="checkbox" />
                <span>Sync Period Across All Registers</span>
              </label>
              <button type="button" class="btn btn-secondary btn-sm" @click="resetFilters">
                Reset
              </button>
            </div>
          </div>

          <!-- Metric Summary Ribbon -->
          <div class="register-metric-ribbon">
            <div class="register-metric-card">
              <div class="metric-card-label">Total Vouchers</div>
              <div class="metric-card-val navy-val">
                {{ overallTotals.vouchersCount }}
              </div>
            </div>

            <div class="register-metric-card">
              <div class="metric-card-label">Total Packages</div>
              <div class="metric-card-val navy-val">
                {{ overallTotals.pkgs ? formatNumber(overallTotals.pkgs) : '0' }} Pkgs
              </div>
            </div>

            <div class="register-metric-card">
              <div class="metric-card-label">Total Weight (Qtls)</div>
              <div class="metric-card-val navy-val">
                {{ formatNumber(overallTotals.weight) }} Qtl
              </div>
            </div>

            <div class="register-metric-card">
              <div class="metric-card-label">Taxable Subtotal ({{ currencySymbol }})</div>
              <div class="metric-card-val navy-val">
                {{ formatMoney(overallTotals.taxable) }}
              </div>
              <div v-if="currencyMode === 'USD'" class="metric-sub-val">
                ₹ {{ formatCurrency(overallTotals.taxable) }}
              </div>
            </div>

            <div class="register-metric-card metric-card-gst">
              <div class="metric-card-label green-text">Total Tax (GST) ({{ currencySymbol }})</div>
              <div class="metric-card-val green-text">
                {{ formatMoney(overallTotals.tax) }}
              </div>
              <div v-if="currencyMode === 'USD'" class="metric-sub-val">
                ₹ {{ formatCurrency(overallTotals.tax) }}
              </div>
            </div>

            <div class="register-metric-card metric-card-grand">
              <div class="metric-card-label blue-text">Grand Total ({{ currencySymbol }})</div>
              <div class="metric-card-val blue-text">
                {{ formatMoney(overallTotals.total) }}
              </div>
              <div v-if="currencyMode === 'USD'" class="metric-sub-val">
                ₹ {{ formatCurrency(overallTotals.total) }}
              </div>
            </div>

            <div class="register-metric-card metric-card-brokerage">
              <div class="metric-card-label brk-text">Total Brokerage ({{ currencySymbol }})</div>
              <div class="metric-card-val brk-text">
                {{ formatMoney(overallTotals.brokerage) }}
              </div>
              <div v-if="currencyMode === 'USD'" class="metric-sub-val">
                ₹ {{ formatCurrency(overallTotals.brokerage) }}
              </div>
            </div>
          </div>

          <!-- Mobile Scroll Cue Banner -->
          <div class="mobile-scroll-cue">
            <span class="cue-icon">↔</span>
            <span>Scroll horizontally to view all 14 register columns</span>
          </div>

          <!-- VIEW MODE 1: 14-COLUMN BROKER-GROUPED DETAILED REGISTER -->
          <div v-if="registerViewMode === 'detailed'" class="register-table-wrapper">
            <table class="data-table register-data-table">
              <thead>
                <tr>
                  <th style="min-width: 90px;">Ref No</th>
                  <th style="min-width: 140px;">Inv No</th>
                  <th style="min-width: 100px;">Date</th>
                  <th style="min-width: 220px;">Party Name</th>
                  <th style="min-width: 200px;">Item Name</th>
                  <th style="min-width: 95px; text-align: right;">No of Pkgs</th>
                  <th style="min-width: 120px; text-align: right;">Weight in Qtls.</th>
                  <th style="min-width: 110px; text-align: right;">Rate ({{ currencySymbol }})</th>
                  <th style="min-width: 125px; text-align: right;">Taxable Amt ({{ currencySymbol }})</th>
                  <th style="min-width: 105px; text-align: right;">Tax Amt ({{ currencySymbol }})</th>
                  <th style="min-width: 125px; text-align: right;">Total Amt ({{ currencySymbol }})</th>
                  <th style="min-width: 110px; text-align: right;">Brokerage Rate</th>
                  <th style="min-width: 110px; text-align: center;">Per qtl/Bag %</th>
                  <th style="min-width: 120px; text-align: right;">Brokerage Amt ({{ currencySymbol }})</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="groupedBrokerRecords.length === 0">
                  <td colspan="14" class="empty-cell">
                    No {{ (currentType === 'Sell' || currentType === 'Sales') ? 'Sales' : 'Purchase' }} entries found for selected criteria.
                  </td>
                </tr>

                <template v-for="grp in groupedBrokerRecords" :key="grp.broker_key">
                  <!-- Broker Group Header Row -->
                  <tr class="broker-group-header-row">
                    <td colspan="14">
                      <div class="broker-group-header-content">
                        <span>🤝 <strong>{{ grp.broker_title }}</strong></span>
                        <div class="broker-header-badges">
                          <span class="badge badge-blue">{{ grp.lines.length }} Line {{ grp.lines.length === 1 ? 'Item' : 'Items' }}</span>
                          <span class="badge badge-purple">{{ grp.vouchers.length }} {{ grp.vouchers.length === 1 ? 'Voucher' : 'Vouchers' }}</span>
                        </div>
                      </div>
                    </td>
                  </tr>

                  <!-- Line Item Rows -->
                  <tr v-for="(l, lIdx) in grp.lines" :key="l.inv_no + '-' + lIdx" class="register-item-row">
                    <td class="col-ref">
                      <span v-if="l.ref_no" class="ref-badge">{{ l.ref_no }}</span>
                      <span v-else class="text-muted">—</span>
                    </td>
                    <td class="col-id">
                      <button
                        type="button"
                        class="btn-voucher-link"
                        @click="openVoucherDetail(l.inv_no, (currentType === 'Sell' || currentType === 'Sales') ? 'Broker Sales Entry' : 'Broker Purchase Entry')"
                        title="View Full Voucher Details"
                      >
                        {{ l.inv_no }} ↗
                      </button>
                    </td>
                    <td class="col-date">{{ l.posting_date }}</td>
                    <td class="col-party">
                      <div class="party-name-cell">{{ l.party_name }}</div>
                    </td>
                    <td class="col-item">
                      <div class="item-name-cell">
                        <span class="item-name-title">{{ cleanItemText(l.item_name) }}</span>
                        <span v-if="l.stock_group" class="badge badge-purple group-pill">
                          🏷️ {{ cleanItemText(l.stock_group) }}
                        </span>
                      </div>
                    </td>
                    <td class="text-right">
                      {{ l.bags ? formatNumber(l.bags) : '—' }}
                    </td>
                    <td class="text-right font-semibold">
                      {{ formatNumber(l.quantity) }}
                    </td>
                    <td class="text-right">
                      {{ formatMoney(l.rate) }}
                    </td>
                    <td class="text-right font-semibold navy-val">
                      {{ formatMoney(l.taxable_amt) }}
                    </td>
                    <td class="text-right green-text">
                      {{ l.tax_amt ? formatMoney(l.tax_amt) : '—' }}
                    </td>
                    <td class="text-right font-bold blue-text">
                      {{ formatMoney(l.total_amt) }}
                    </td>
                    <td class="text-right font-mono">
                      {{ l.brokerage_rate }}
                    </td>
                    <td class="text-center">
                      <span
                        class="badge"
                        :class="l.brokerage_method === 'Percentage' ? 'badge-blue' : (l.brokerage_method === 'Per Bag' ? 'badge-amber' : 'badge-green')"
                        style="font-size: 11px;"
                      >
                        {{ formatBrokerageMethod(l.brokerage_method) }}
                      </span>
                    </td>
                    <td class="text-right font-extrabold brk-text">
                      {{ formatMoney(l.brokerage_amt) }}
                    </td>
                  </tr>

                  <!-- Totals Row for This Broker Group -->
                  <tr class="broker-group-totals-row">
                    <td colspan="4" class="totals-title-cell">
                      Totals
                    </td>
                    <td class="totals-cell font-bold">Totals</td>
                    <td class="text-right totals-val font-bold">
                      {{ grp.totals.pkgs ? formatNumber(grp.totals.pkgs) : '—' }}
                    </td>
                    <td class="text-right totals-val font-bold">
                      {{ formatNumber(grp.totals.weight) }}
                    </td>
                    <td></td>
                    <td class="text-right totals-val font-bold navy-val">
                      {{ formatMoney(grp.totals.taxable) }}
                    </td>
                    <td class="text-right totals-val font-bold green-text">
                      {{ grp.totals.tax ? formatMoney(grp.totals.tax) : '—' }}
                    </td>
                    <td class="text-right totals-val font-extrabold blue-text">
                      {{ formatMoney(grp.totals.total) }}
                    </td>
                    <td></td>
                    <td></td>
                    <td class="text-right totals-val font-extrabold brk-text">
                      {{ formatMoney(grp.totals.brokerage) }}
                    </td>
                  </tr>
                </template>

                <!-- Overall Register Grand Totals Row -->
                <tr v-if="groupedBrokerRecords.length > 0" class="register-overall-totals-row">
                  <td colspan="5" class="overall-totals-title">
                    Overall Register Grand Totals:
                  </td>
                  <td class="text-right overall-totals-val">
                    {{ overallTotals.pkgs ? formatNumber(overallTotals.pkgs) : '—' }}
                  </td>
                  <td class="text-right overall-totals-val">
                    {{ formatNumber(overallTotals.weight) }}
                  </td>
                  <td></td>
                  <td class="text-right overall-totals-val">
                    {{ formatMoney(overallTotals.taxable) }}
                  </td>
                  <td class="text-right overall-totals-val" style="color: #86efac;">
                    {{ formatMoney(overallTotals.tax) }}
                  </td>
                  <td class="text-right overall-totals-val" style="color: #93c5fd;">
                    {{ formatMoney(overallTotals.total) }}
                  </td>
                  <td></td>
                  <td></td>
                  <td class="text-right overall-totals-val" style="color: #4ade80;">
                    {{ formatMoney(overallTotals.brokerage) }}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- VIEW MODE 2: CONSOLIDATED VOUCHER SUMMARY TABLE -->
          <div v-else-if="registerViewMode === 'voucher_summary'" class="register-table-wrapper">
            <table class="data-table register-data-table">
              <thead>
                <tr>
                  <th style="min-width: 95px;">Date</th>
                  <th style="min-width: 130px;">Voucher No.</th>
                  <th style="min-width: 180px;">Party Name</th>
                  <th style="min-width: 160px;">Broker</th>
                  <th style="min-width: 110px; text-align: right;">Total ({{ currencySymbol }})</th>
                  <th style="min-width: 110px; text-align: right;">Paid ({{ currencySymbol }})</th>
                  <th style="min-width: 110px; text-align: right;">Balance ({{ currencySymbol }})</th>
                  <th style="min-width: 100px; text-align: center;">Settlement</th>
                  <th style="min-width: 100px; text-align: right;">Brokerage ({{ currencySymbol }})</th>
                  <th style="min-width: 110px; text-align: center;">Multi-Entries</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="voucherSummaryList.length === 0">
                  <td colspan="10" class="empty-cell">
                    No vouchers found for selected criteria.
                  </td>
                </tr>
                <tr v-for="v in voucherSummaryList" :key="v.voucher_no">
                  <td>{{ v.date }}</td>
                  <td class="col-id">
                    <button
                      type="button"
                      class="btn-voucher-link"
                      @click="openVoucherDetail(v.voucher_no, (currentType === 'Sell' || currentType === 'Sales') ? 'Broker Sales Entry' : 'Broker Purchase Entry')"
                      title="View Full Voucher Details"
                    >
                      {{ v.voucher_no }} ↗
                    </button>
                  </td>
                  <td>
                    <div class="party-name-cell">{{ v.party_name }}</div>
                  </td>
                  <td>
                    <div style="font-weight: 600; color: var(--navy);">{{ v.broker_name }}</div>
                  </td>
                  <td class="text-right font-bold blue-text">
                    {{ formatMoney(v.total_amount) }}
                  </td>
                  <td class="text-right font-bold green-text">
                    {{ formatMoney(v.paid_amount) }}
                  </td>
                  <td class="text-right font-bold" :style="{ color: v.balance_amount > 0 ? 'var(--amber)' : 'var(--green)' }">
                    {{ formatMoney(v.balance_amount) }}
                  </td>
                  <td style="text-align: center;">
                    <span
                      class="badge"
                      :class="v.settlement_status === 'Settled' ? 'badge-green' : (v.settlement_status === 'Partially Settled' ? 'badge-amber' : 'badge-purple')"
                      style="font-size: 10.5px; padding: 2px 6px;"
                    >
                      {{ v.settlement_status }}
                    </span>
                  </td>
                  <td class="text-right font-extrabold brk-text">
                    {{ formatMoney(v.brokerage_amount) }}
                  </td>
                  <td style="text-align: center;">
                    <button
                      type="button"
                      class="btn btn-sm btn-secondary"
                      style="font-size: 11px; padding: 2px 8px; font-weight: 700;"
                      @click="openVoucherLedger(v.voucher_no, (currentType === 'Sell' || currentType === 'Sales') ? 'Broker Sales Entry' : 'Broker Purchase Entry')"
                      title="View all payment installments and running balance"
                    >
                      <span>📑 Entries ({{ v.payment_entries_count || 0 }})</span>
                    </button>
                  </td>
                </tr>

                <!-- Summary Table Footer -->
                <tr v-if="voucherSummaryList.length > 0" class="register-overall-totals-row">
                  <td colspan="4" class="overall-totals-title">
                    Total ({{ voucherSummaryList.length }} Vouchers):
                  </td>
                  <td class="text-right overall-totals-val" style="color: #93c5fd;">
                    {{ formatMoney(overallTotals.total) }}
                  </td>
                  <td class="text-right overall-totals-val" style="color: #86efac;">
                    {{ formatMoney(overallTotals.paid) }}
                  </td>
                  <td class="text-right overall-totals-val" style="color: #fde047;">
                    {{ formatMoney(overallTotals.balance) }}
                  </td>
                  <td></td>
                  <td class="text-right overall-totals-val" style="color: #4ade80;">
                    {{ formatMoney(overallTotals.brokerage) }}
                  </td>
                  <td></td>
                </tr>
              </tbody>
            </table>
          </div>
        </template>

        <!-- ======================================================== -->
        <!-- VIEW 2.5: ITEM-WISE COMMODITY REGISTER                   -->
        <!-- ======================================================== -->
        <template v-else-if="currentType === 'ItemWise'">
          <!-- Filter Bar with Period-Wise Selector -->
          <div class="register-filter-bar">
            <!-- Period-Wise Date Filter Component -->
            <div style="flex: 1 1 100%; margin-bottom: 6px;">
              <PeriodFilter
                :from-date="itemFilters.from_date"
                :to-date="itemFilters.to_date"
                @change="onPeriodChangeItemWise"
              />
            </div>

            <div class="form-group filter-broker">
              <label>Filter by Broker</label>
              <TypeaheadSelect
                v-model="itemFilters.broker"
                :label="itemFilters.broker_name"
                placeholder="All Brokers..."
                :fetch-fn="searchBrokers"
                @change="onItemBrokerFilter"
              />
            </div>

            <div class="filter-actions" style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap;">
              <div class="register-currency-toggle" title="Switch Currency View">
                <div class="curr-pill-box">
                  <button
                    type="button"
                    class="btn btn-sm curr-select-btn"
                    :class="currencyMode === 'INR' ? 'btn-primary' : 'btn-secondary'"
                    @click="setCurrencyMode('INR')"
                  >
                    ₹ INR
                  </button>
                  <button
                    type="button"
                    class="btn btn-sm curr-select-btn"
                    :class="currencyMode === 'USD' ? 'btn-primary' : 'btn-secondary'"
                    @click="setCurrencyMode('USD')"
                  >
                    $ USD (Rate: ₹{{ dollarState.rate.toFixed(2) }})
                  </button>
                </div>
              </div>
              <button
                type="button"
                class="btn btn-sm btn-success"
                style="font-weight: 700; display: inline-flex; align-items: center; gap: 6px;"
                @click="exportItemWiseCSV"
              >
                <span>📥 Export CSV</span>
              </button>
              <button type="button" class="btn btn-secondary btn-sm" @click="resetItemFilters">
                Reset Filters
              </button>
            </div>
          </div>

          <!-- Metric Summary Ribbon -->
          <div class="register-metric-ribbon">
            <div class="register-metric-card">
              <div class="metric-card-label">Total Commodities</div>
              <div class="metric-card-val" style="color: #7c3aed;">
                {{ itemSummary.total_items }}
              </div>
            </div>

            <div class="register-metric-card metric-card-grand">
              <div class="metric-card-label blue-text">Purchase Volume</div>
              <div class="metric-card-val blue-text">
                {{ formatNumber(itemSummary.total_purchase_qty) }} Qtl
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
                Trade: {{ formatMoney(itemSummary.total_purchase_trade) }}
              </div>
            </div>

            <div class="register-metric-card metric-card-gst">
              <div class="metric-card-label green-text">Sales Volume</div>
              <div class="metric-card-val green-text">
                {{ formatNumber(itemSummary.total_sales_qty) }} Qtl
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
                Trade: {{ formatMoney(itemSummary.total_sales_trade) }}
              </div>
            </div>

            <div class="register-metric-card">
              <div class="metric-card-label">Overall Trade Volume</div>
              <div class="metric-card-val navy-val">
                {{ formatMoney(itemSummary.overall_trade) }}
              </div>
            </div>

            <div class="register-metric-card metric-card-brokerage">
              <div class="metric-card-label brk-text">Combined Brokerage</div>
              <div class="metric-card-val brk-text">
                {{ formatMoney(itemSummary.overall_brokerage) }}
              </div>
            </div>

            <div class="register-metric-card">
              <div class="metric-card-label">Total Vouchers</div>
              <div class="metric-card-val navy-val">
                {{ itemSummary.total_vouchers }}
              </div>
            </div>
          </div>

          <!-- Mobile Scroll Cue Banner -->
          <div class="mobile-scroll-cue">
            <span class="cue-icon">↔</span>
            <span>Scroll horizontally to view all item columns</span>
          </div>

          <!-- Table of Item-Wise Entries -->
          <div class="register-table-wrapper">
            <table class="data-table register-data-table">
              <thead>
                <tr>
                  <th>Commodity / Item</th>
                  <th>Stock Group</th>
                  <th style="text-align: right;">Purchase Qty (Qtl)</th>
                  <th style="text-align: right;">Purchase Trade ({{ currencySymbol }})</th>
                  <th style="text-align: right;">Purchase Brk ({{ currencySymbol }})</th>
                  <th style="text-align: right;">Sales Qty (Qtl)</th>
                  <th style="text-align: right;">Sales Trade ({{ currencySymbol }})</th>
                  <th style="text-align: right;">Sales Brk ({{ currencySymbol }})</th>
                  <th style="text-align: right;">Net Qty (Qtl)</th>
                  <th style="text-align: right;">Total Trade ({{ currencySymbol }})</th>
                  <th style="text-align: right;">Total Brk ({{ currencySymbol }})</th>
                  <th style="text-align: center;">Transactions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="itemRecords.length === 0">
                  <td colspan="12" style="text-align: center; padding: 36px; color: var(--muted);">
                    No item-wise data found for selected criteria.
                  </td>
                </tr>
                <template v-for="itm in itemRecords" :key="itm.item_code">
                  <tr>
                    <td>
                      <div style="font-weight: 700; color: var(--navy);">{{ itm.item_name }}</div>
                      <div style="font-size: 11px; color: var(--muted); font-family: var(--font-mono);">{{ itm.item_code }}</div>
                    </td>
                    <td>
                      <span class="badge badge-purple" style="font-size: 11px;">🏷️ {{ itm.stock_group }}</span>
                    </td>
                    <td style="text-align: right; color: var(--blue); font-weight: 600;">
                      {{ formatNumber(itm.purchase_qty) }}
                    </td>
                    <td style="text-align: right;">{{ formatMoney(itm.purchase_trade) }}</td>
                    <td style="text-align: right; color: var(--blue);">{{ formatMoney(itm.purchase_brokerage) }}</td>
                    <td style="text-align: right; color: #166534; font-weight: 600;">
                      {{ formatNumber(itm.sales_qty) }}
                    </td>
                    <td style="text-align: right;">{{ formatMoney(itm.sales_trade) }}</td>
                    <td style="text-align: right; color: #166534;">{{ formatMoney(itm.sales_brokerage) }}</td>
                    <td style="text-align: right; font-weight: 700;" :style="itm.net_qty >= 0 ? 'color: var(--blue);' : 'color: #dc2626;'">
                      {{ formatNumber(itm.net_qty) }}
                    </td>
                    <td style="text-align: right; font-weight: 700; color: var(--navy);">
                      {{ formatMoney(itm.total_trade) }}
                    </td>
                    <td style="text-align: right; font-weight: 800; color: var(--green);">
                      {{ formatMoney(itm.total_brokerage) }}
                    </td>
                    <td style="text-align: center;">
                      <button
                        type="button"
                        class="btn btn-secondary btn-sm"
                        style="font-size: 11px;"
                        @click="toggleItemExpand(itm.item_code)"
                      >
                        {{ expandedItems[itm.item_code] ? '▲ Hide' : `▼ View (${itm.vouchers.length})` }}
                      </button>
                    </td>
                  </tr>

                  <!-- Collapsible Item Transactions Table -->
                  <tr v-if="expandedItems[itm.item_code]">
                    <td colspan="12" style="background: var(--panel-soft); padding: 12px 18px;">
                      <div style="font-weight: 700; font-size: 12.5px; color: var(--navy); margin-bottom: 8px;">
                        📜 Booked Vouchers for {{ itm.item_name }} ({{ itm.item_code }}):
                      </div>
                      <table class="data-table" style="background: var(--panel); border: 1px solid var(--line);">
                        <thead>
                          <tr>
                            <th>Voucher ID</th>
                            <th>Type</th>
                            <th>Date</th>
                            <th>Broker (Sole Party)</th>
                            <th style="text-align: right;">Qty (Qtl)</th>
                            <th style="text-align: right;">Bags</th>
                            <th style="text-align: right;">Rate ({{ currencySymbol }})</th>
                            <th style="text-align: right;">Trade Amount ({{ currencySymbol }})</th>
                            <th style="text-align: right;">Brokerage ({{ currencySymbol }})</th>
                            <th style="text-align: center;">Status</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr v-for="v in itm.vouchers" :key="v.voucher + v.voucher_type">
                            <td style="font-family: var(--font-mono); font-weight: 600;">
                              <button
                                type="button"
                                class="btn-voucher-link"
                                @click="openVoucherDetail(v.voucher, v.voucher_type === 'Purchase' ? 'Broker Purchase Entry' : 'Broker Sales Entry')"
                                title="View Full Voucher Details"
                              >
                                {{ v.voucher }} ↗
                              </button>
                            </td>
                            <td>
                              <span class="badge" :class="v.voucher_type === 'Purchase' ? 'badge-blue' : 'badge-green'">
                                {{ v.voucher_type }}
                              </span>
                            </td>
                            <td>{{ v.posting_date }}</td>
                            <td style="font-weight: 600;">{{ v.broker_name || v.broker }}</td>
                            <td style="text-align: right;">{{ formatNumber(v.quantity) }}</td>
                            <td style="text-align: right;">{{ formatNumber(v.bags) }}</td>
                            <td style="text-align: right;">{{ formatMoney(v.rate) }}</td>
                            <td style="text-align: right; font-weight: 600; color: var(--navy);">
                              {{ formatMoney(v.trade_amount) }}
                            </td>
                            <td style="text-align: right; font-weight: 800; color: var(--green);">
                              {{ formatMoney(v.brokerage_amount) }}
                            </td>
                            <td style="text-align: center;">
                              <span class="badge badge-green">{{ v.status }}</span>
                            </td>
                          </tr>
                        </tbody>
                      </table>
                    </td>
                  </tr>
                </template>
              </tbody>
            </table>
          </div>
        </template>

        <!-- ======================================================== -->
        <!-- VIEW 3: SALES OUTSTANDING REGISTER (DEDICATED)           -->
        <!-- ======================================================== -->
        <template v-else-if="currentType === 'SalesOutstanding'">
          <!-- Sub-Tab Navigation Bar -->
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; border-bottom: 2px solid var(--line); padding-bottom: 8px; flex-wrap: wrap; gap: 10px;">
            <div style="display: flex; gap: 6px;">
              <button
                type="button"
                class="btn btn-sm"
                :class="outstandingSubTab === 'brokers' ? 'btn-primary' : 'btn-secondary'"
                @click="outstandingSubTab = 'brokers'"
              >
                <span>🏢 Broker-Wise Outstandings</span>
                <span class="badge badge-amber" style="margin-left: 4px;">{{ outSummary.brokers_with_dues }} Due</span>
              </button>

              <button
                type="button"
                class="btn btn-sm"
                :class="outstandingSubTab === 'vouchers' ? 'btn-primary' : 'btn-secondary'"
                @click="outstandingSubTab = 'vouchers'"
              >
                <span>📋 Voucher-Wise Detailed Log</span>
                <span class="badge badge-blue" style="margin-left: 4px;">{{ outSummary.pending_vouchers }} Pending</span>
              </button>

              <button
                type="button"
                class="btn btn-sm"
                :class="outstandingSubTab === 'ageing' ? 'btn-primary' : 'btn-secondary'"
                @click="outstandingSubTab = 'ageing'"
              >
                <span>⏳ Ageing Breakdown</span>
              </button>
            </div>

            <div style="display: flex; gap: 8px; align-items: center;">
              <!-- Currency Selector: INR vs USD -->
              <div class="register-currency-toggle" title="Switch Currency View (USD / INR)">
                <div class="curr-pill-box">
                  <button
                    type="button"
                    class="btn btn-sm curr-select-btn"
                    :class="currencyMode === 'INR' ? 'btn-primary' : 'btn-secondary'"
                    @click="setCurrencyMode('INR')"
                  >
                    ₹ INR
                  </button>
                  <button
                    type="button"
                    class="btn btn-sm curr-select-btn"
                    :class="currencyMode === 'USD' ? 'btn-primary' : 'btn-secondary'"
                    @click="setCurrencyMode('USD')"
                  >
                    $ USD (Rate: ₹{{ dollarState.rate.toFixed(2) }})
                  </button>
                </div>
              </div>

              <span style="font-size: 11.5px; color: var(--muted); font-weight: 600;">Status:</span>
              <select
                v-model="outFilters.settlement_status"
                style="padding: 4px 8px; font-size: 12px; border-radius: 4px;"
                @change="loadSalesOutstanding"
              >
                <option value="All">All Vouchers</option>
                <option value="Pending">Pending Dues Only</option>
                <option value="Partially Settled">Partially Settled</option>
                <option value="Settled">Settled Only</option>
              </select>
            </div>
          </div>

          <!-- Outstanding Filter Bar with Period-Wise Selector -->
          <div class="register-filter-bar">
            <!-- Period-Wise Date Filter Component -->
            <div style="flex: 1 1 100%; margin-bottom: 6px;">
              <PeriodFilter
                :from-date="outFilters.from_date"
                :to-date="outFilters.to_date"
                @change="onPeriodChangeSalesOutstanding"
              />
            </div>

            <div class="form-group filter-broker">
              <label>Filter Broker</label>
              <TypeaheadSelect
                v-model="outFilters.broker"
                :label="outFilters.broker_name"
                placeholder="All Brokers..."
                :fetch-fn="searchSellBrokers"
                @change="onOutBrokerFilter"
              />
            </div>

            <div class="form-group" style="flex: 1 1 200px; min-width: 180px;">
              <label>Instant Search (Voucher / Broker / Item)</label>
              <input
                v-model="outFilters.query"
                type="text"
                placeholder="Filter results..."
                @input="loadSalesOutstanding"
              />
            </div>

            <div class="filter-actions" style="display: flex; gap: 8px; align-items: center;">
              <button
                type="button"
                class="btn btn-sm btn-success"
                style="font-weight: 700; display: inline-flex; align-items: center; gap: 6px;"
                @click="exportOutstandingCSV"
              >
                <span>📥 Export CSV</span>
              </button>
              <button type="button" class="btn btn-secondary btn-sm" @click="resetOutFilters">
                Reset
              </button>
            </div>
          </div>

          <!-- Outstanding KPI Ribbon -->
          <div class="register-metric-ribbon">
            <!-- Total Brokerage Due (Highlighted in Amber/Red) -->
            <div class="register-metric-card" style="background: #fff8eb; border-color: #fde68a;">
              <div class="metric-card-label" style="color: #b45309;">Brokerage Due (Sell) ({{ currencySymbol }})</div>
              <div class="metric-card-val" style="color: #d97706;">
                {{ formatMoney(outSummary.total_brokerage_outstanding) }}
              </div>
              <div style="font-size: 11px; color: #92400e; margin-top: 4px;">
                Settled: {{ formatMoney(outSummary.total_brokerage_settled) }}
              </div>
            </div>

            <!-- Total Sales Trade Outstanding -->
            <div class="register-metric-card">
              <div class="metric-card-label">Trade Volume Outstanding ({{ currencySymbol }})</div>
              <div class="metric-card-val navy-val">
                {{ formatMoney(outSummary.total_trade_outstanding) }}
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 4px;">
                Total Billed: {{ formatMoney(outSummary.total_trade_volume) }}
              </div>
            </div>

            <!-- Pending Vouchers Count -->
            <div class="register-metric-card">
              <div class="metric-card-label">Pending Sales Vouchers</div>
              <div class="metric-card-val navy-val">
                {{ outSummary.pending_vouchers }}
                <span style="font-size: 13px; font-weight: normal; color: var(--muted);">/ {{ outSummary.total_vouchers }}</span>
              </div>
              <div style="font-size: 11px; color: var(--green); margin-top: 4px;">
                ✓ {{ outSummary.settled_vouchers }} Settled
              </div>
            </div>

            <!-- Brokers with Dues -->
            <div class="register-metric-card">
              <div class="metric-card-label">Brokers With Pending Dues</div>
              <div class="metric-card-val navy-val">
                {{ outSummary.brokers_with_dues }}
                <span style="font-size: 13px; font-weight: normal; color: var(--muted);">/ {{ outSummary.total_brokers }}</span>
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 4px;">
                Volume: {{ formatNumber(outSummary.total_qty) }} Qtl
              </div>
            </div>
          </div>

          <!-- SUB-VIEW A: BROKER-WISE GROUPED SUMMARY -->
          <div v-if="outstandingSubTab === 'brokers'">
            <div class="mobile-scroll-cue">
              <span class="cue-icon">↔</span>
              <span>Scroll horizontally to view all broker summary columns</span>
            </div>
            <div class="register-table-wrapper">
              <table class="data-table register-data-table">
              <thead>
                <tr>
                  <th>Broker Name &amp; ID</th>
                  <th>Location</th>
                  <th>Contact</th>
                  <th style="text-align: right;">Sales Vouchers</th>
                  <th style="text-align: right;">Qty (Qtl)</th>
                  <th style="text-align: right;">Total Trade ({{ currencySymbol }})</th>
                  <th style="text-align: right;">Trade Due ({{ currencySymbol }})</th>
                  <th style="text-align: right;">Brokerage Billed ({{ currencySymbol }})</th>
                  <th style="text-align: right;">Brokerage Due ({{ currencySymbol }})</th>
                  <th style="text-align: center;">Status</th>
                  <th style="text-align: center;">Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="brokerSummary.length === 0">
                  <td colspan="11" style="text-align: center; padding: 36px; color: var(--muted);">
                    No sales broker outstandings found.
                  </td>
                </tr>
                <template v-for="b in brokerSummary" :key="b.broker">
                  <tr :style="b.total_brokerage_outstanding > 0 ? 'background: rgba(192, 122, 17, 0.03);' : ''">
                    <td>
                      <div style="font-weight: 700; color: var(--navy);">{{ b.broker_name }}</div>
                      <div style="font-size: 11px; color: var(--muted); font-family: var(--font-mono);">{{ b.broker }}</div>
                    </td>
                    <td>{{ b.city || '—' }}</td>
                    <td>{{ b.mobile_no || '—' }}</td>
                    <td style="text-align: right;">
                      <span style="font-weight: 700;">{{ b.vouchers_count }}</span>
                      <span v-if="b.pending_vouchers_count > 0" class="badge badge-amber" style="margin-left: 4px; font-size: 9.5px;">
                        {{ b.pending_vouchers_count }} due
                      </span>
                    </td>
                    <td style="text-align: right;">{{ formatNumber(b.total_quantity) }}</td>
                    <td style="text-align: right;">{{ formatMoney(b.total_trade_amount) }}</td>
                    <td style="text-align: right; font-weight: 700; color: var(--navy);">
                      {{ formatMoney(b.total_trade_outstanding) }}
                    </td>
                    <td style="text-align: right;">{{ formatMoney(b.total_brokerage) }}</td>
                    <td
                      style="text-align: right; font-weight: 800; font-size: 14px;"
                      :style="b.total_brokerage_outstanding > 0 ? 'color: #d97706;' : 'color: var(--green);'"
                    >
                      {{ formatMoney(b.total_brokerage_outstanding) }}
                    </td>
                    <td style="text-align: center;">
                      <span v-if="b.status === 'Settled'" class="badge badge-green">Settled</span>
                      <span v-else-if="b.status === 'High Due'" class="badge badge-red">High Due</span>
                      <span v-else class="badge badge-amber">Due</span>
                    </td>
                    <td style="text-align: center;">
                      <button
                        type="button"
                        class="btn btn-secondary btn-sm"
                        style="font-size: 11px;"
                        @click="toggleBrokerExpand(b.broker)"
                      >
                        {{ expandedBrokers[b.broker] ? '▲ Hide Vouchers' : '▼ View Vouchers (' + b.vouchers.length + ')' }}
                      </button>
                    </td>
                  </tr>

                  <!-- Expanded Voucher Rows for this Broker -->
                  <tr v-if="expandedBrokers[b.broker]">
                    <td colspan="11" style="background: var(--panel-soft); padding: 12px 18px;">
                      <div style="font-weight: 700; font-size: 12.5px; color: var(--navy); margin-bottom: 8px;">
                        📜 Sales Vouchers for {{ b.broker_name }} ({{ b.broker }}):
                      </div>
                      <table class="data-table" style="background: var(--panel); border: 1px solid var(--line);">
                        <thead>
                          <tr>
                            <th>Voucher ID</th>
                            <th>Date</th>
                            <th>Commodity / Item</th>
                            <th style="text-align: right;">Qty (Qtl)</th>
                            <th style="text-align: right;">Rate ({{ currencySymbol }})</th>
                            <th style="text-align: right;">Trade Due ({{ currencySymbol }})</th>
                            <th>Brokerage Method</th>
                            <th style="text-align: right;">Brokerage Due ({{ currencySymbol }})</th>
                            <th style="text-align: center;">Settlement</th>
                            <th style="text-align: center;">Action</th>
                          </tr>
                        </thead>
                        <tbody>
                          <tr v-for="v in b.vouchers" :key="v.name">
                            <td style="font-family: var(--font-mono); font-weight: 600;">
                              <button
                                type="button"
                                class="btn-voucher-link"
                                @click="openVoucherDetail(v.name, 'Broker Sales Entry')"
                                title="View Full Voucher Details"
                              >
                                {{ v.name }} ↗
                              </button>
                            </td>
                            <td>{{ v.posting_date }}</td>
                            <td>
                              <div style="font-weight: 600; color: var(--navy);">{{ cleanItemText(v.item_name || v.item) }}</div>
                              <div v-if="getStockGroups(v).length > 0" class="selected-groups-row" style="margin-top: 2px;">
                                <span v-for="grp in getStockGroups(v)" :key="grp" class="badge badge-purple group-pill" style="font-size: 9.5px;">
                                  🏷️ {{ grp }}
                                </span>
                              </div>
                            </td>
                            <td style="text-align: right;">{{ formatNumber(v.quantity) }}</td>
                            <td style="text-align: right;">{{ formatMoney(v.rate) }}</td>
                            <td style="text-align: right; font-weight: 700;">{{ formatMoney(v.outstanding_amount) }}</td>
                            <td>{{ v.brokerage_method }} ({{ v.brokerage_rate }})</td>
                            <td style="text-align: right; font-weight: 800; color: #d97706;">
                              {{ formatMoney(v.outstanding_brokerage) }}
                            </td>
                            <td style="text-align: center;">
                              <span
                                class="badge"
                                :class="v.settlement_status === 'Settled' ? 'badge-green' : (v.settlement_status === 'Partially Settled' ? 'badge-blue' : 'badge-amber')"
                              >
                                {{ v.settlement_status }}
                              </span>
                            </td>
                            <td style="text-align: center;">
                              <button
                                v-if="v.settlement_status !== 'Settled'"
                                type="button"
                                class="btn btn-sm"
                                style="background: var(--green); color: #fff; font-size: 11px;"
                                @click="openSettleModal(v)"
                              >
                                ⚡ Settle
                              </button>
                              <span v-else style="color: var(--green); font-size: 11px; font-weight: 700;">✓ Settled</span>
                            </td>
                          </tr>
                        </tbody>
                      </table>
                    </td>
                  </tr>
                </template>
              </tbody>
            </table>
          </div>
        </div>

        <!-- SUB-VIEW B: VOUCHER-WISE DETAILED LOG -->
          <div v-else-if="outstandingSubTab === 'vouchers'">
            <div class="mobile-scroll-cue">
              <span class="cue-icon">↔</span>
              <span>Scroll horizontally to view all voucher columns</span>
            </div>
            <div class="register-table-wrapper">
              <table class="data-table register-data-table">
                <thead>
                  <tr>
                    <th>Voucher ID</th>
                    <th>Date &amp; Ageing</th>
                    <th>Broker</th>
                    <th>Item / Commodity</th>
                    <th style="text-align: right;">Qty (Qtl)</th>
                    <th style="text-align: right;">Bags</th>
                    <th style="text-align: right;">Sale Rate (₹)</th>
                    <th style="text-align: right;">Total Trade (₹)</th>
                    <th style="text-align: right;">Trade Due (₹)</th>
                    <th>Method &amp; Rate</th>
                    <th style="text-align: right;">Brokerage (₹)</th>
                    <th style="text-align: right;">Brokerage Due (₹)</th>
                    <th style="text-align: center;">Settlement</th>
                    <th style="text-align: center;">Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="outRecords.length === 0">
                    <td colspan="14" style="text-align: center; padding: 36px; color: var(--muted);">
                      No sales vouchers found for selected filters.
                    </td>
                  </tr>
                  <tr
                    v-for="v in outRecords"
                    :key="v.name"
                    :style="v.outstanding_brokerage > 0 ? 'background: rgba(192, 122, 17, 0.03);' : ''"
                  >
                    <td style="font-family: var(--font-mono); font-weight: 600; font-size: 12px;">
                      <button
                        type="button"
                        class="btn-voucher-link"
                        @click="openVoucherDetail(v.name, 'Broker Sales Entry')"
                        title="View Full Voucher Details"
                      >
                        {{ v.name }} ↗
                      </button>
                    </td>
                    <td>
                      <div>{{ v.posting_date }}</div>
                      <div style="font-size: 10px; color: var(--muted); font-weight: 600;">
                        {{ v.days_outstanding === 0 ? 'Today' : v.days_outstanding + 'd ago' }} ({{ v.ageing_bucket }})
                      </div>
                    </td>
                    <td>
                      <div style="font-weight: 700; color: var(--navy);">{{ v.broker_name || v.broker }}</div>
                    </td>
                    <td>
                      <div style="font-weight: 600; color: var(--navy);">{{ cleanItemText(v.item_name || v.item) }}</div>
                      <div v-if="getStockGroups(v).length > 0" class="selected-groups-row" style="margin-top: 2px;">
                        <span v-for="grp in getStockGroups(v)" :key="grp" class="badge badge-purple group-pill" style="font-size: 9.5px;">
                          🏷️ {{ grp }}
                        </span>
                      </div>
                    </td>
                  <td style="text-align: right;">{{ formatNumber(v.quantity) }}</td>
                  <td style="text-align: right;">{{ formatNumber(v.bags) }}</td>
                  <td style="text-align: right;">₹{{ formatCurrency(v.rate) }}</td>
                  <td style="text-align: right;">₹{{ formatCurrency(v.trade_amount) }}</td>
                  <td style="text-align: right; font-weight: 700; color: var(--navy);">
                    ₹{{ formatCurrency(v.outstanding_amount) }}
                  </td>
                  <td>
                    <span class="badge badge-blue">{{ v.brokerage_method }}</span>
                    <span style="font-size: 11px; margin-left: 4px;">{{ v.brokerage_rate }}</span>
                  </td>
                  <td style="text-align: right;">₹{{ formatCurrency(v.brokerage_amount) }}</td>
                  <td
                    style="text-align: right; font-weight: 800; font-size: 13.5px;"
                    :style="v.outstanding_brokerage > 0 ? 'color: #d97706;' : 'color: var(--green);'"
                  >
                    ₹{{ formatCurrency(v.outstanding_brokerage) }}
                  </td>
                  <td style="text-align: center;">
                    <span
                      class="badge"
                      :class="v.settlement_status === 'Settled' ? 'badge-green' : (v.settlement_status === 'Partially Settled' ? 'badge-blue' : 'badge-amber')"
                    >
                      {{ v.settlement_status }}
                    </span>
                  </td>
                  <td style="text-align: center;">
                    <button
                      v-if="v.settlement_status !== 'Settled'"
                      type="button"
                      class="btn btn-sm"
                      style="background: var(--green); color: #fff; font-size: 11px;"
                      @click="openSettleModal(v)"
                    >
                      ⚡ Settle
                    </button>
                    <span v-else style="color: var(--green); font-size: 11px; font-weight: 700;">✓ Settled</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- SUB-VIEW C: AGEING BREAKDOWN CARDS -->
          <div v-else-if="outstandingSubTab === 'ageing'">
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; margin-bottom: 20px;">
              <div
                v-for="(data, bucket) in outSummary.ageing_summary"
                :key="bucket"
                style="background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 14px 18px;"
              >
                <div style="font-size: 12px; font-weight: 700; color: var(--navy); text-transform: uppercase;">
                  ⏳ {{ bucket }}
                </div>
                <div style="font-size: 22px; font-weight: 800; color: #d97706; margin-top: 6px;">
                  ₹ {{ formatCurrency(data.brokerage) }}
                </div>
                <div style="font-size: 12px; color: var(--muted); margin-top: 2px;">
                  Brokerage Due across <strong>{{ data.count }}</strong> vouchers
                </div>
                <div style="font-size: 12px; color: var(--navy); font-weight: 600; margin-top: 6px; border-top: 1px solid var(--line); padding-top: 6px;">
                  Trade Due: ₹{{ formatCurrency(data.trade_amount) }}
                </div>
              </div>
            </div>
          </div>
        </template>

        <!-- ======================================================== -->
        <!-- VIEW 4: PAYMENT REGISTER (TRADE OUTFLOW AUDIT)           -->
        <!-- ======================================================== -->
        <template v-else-if="currentType === 'Payment'">
          <!-- Subnav & Actions -->
          <div class="register-subnav-bar">
            <div style="font-size: 13px; font-weight: 800; color: var(--text); display: flex; align-items: center; gap: 8px;">
              <span>💳 Broker Payment Audit Register</span>
              <span class="badge badge-blue">{{ paymentRecords.length }} Payments</span>
            </div>

            <div class="register-top-actions">
              <div class="register-currency-toggle" title="Switch Register Currency View (USD / INR)">
                <span class="curr-toggle-label">Currency:</span>
                <div class="curr-pill-box">
                  <button
                    type="button"
                    class="btn btn-sm curr-select-btn"
                    :class="currencyMode === 'INR' ? 'btn-primary' : 'btn-secondary'"
                    @click="setCurrencyMode('INR')"
                  >
                    ₹ INR
                  </button>
                  <button
                    type="button"
                    class="btn btn-sm curr-select-btn"
                    :class="currencyMode === 'USD' ? 'btn-primary' : 'btn-secondary'"
                    @click="setCurrencyMode('USD')"
                  >
                    $ USD
                  </button>
                </div>
              </div>

              <router-link to="/payment" class="btn btn-sm btn-primary" style="font-weight: 700;">
                <span>+ New Payment (F7)</span>
              </router-link>

              <button
                type="button"
                class="btn btn-sm btn-success"
                style="font-weight: 700; display: inline-flex; align-items: center; gap: 6px;"
                @click="exportPaymentCSV"
              >
                <span>📥 Export CSV</span>
              </button>

              <button
                type="button"
                class="btn btn-sm btn-secondary"
                @click="loadPaymentData"
                title="Reload Entries"
              >
                🔄 Refresh
              </button>
            </div>
          </div>

          <!-- KPI Summary Cards -->
          <div class="stats-grid" style="grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px;">
            <div class="stat-card" style="border-left: 4px solid var(--blue); background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
              <div style="font-size: 11px; text-transform: uppercase; color: var(--muted); font-weight: 700;">Total Paid Amount</div>
              <div style="font-size: 20px; font-weight: 800; color: var(--text); margin-top: 4px;">
                {{ formatMoney(paymentSummary.total_payments_amount) }}
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
                Across {{ paymentSummary.submitted_entries || 0 }} submitted entries
              </div>
            </div>

            <div class="stat-card" style="border-left: 4px solid var(--green); background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
              <div style="font-size: 11px; text-transform: uppercase; color: var(--green); font-weight: 700;">Total Payment Entries</div>
              <div style="font-size: 20px; font-weight: 800; color: var(--green); margin-top: 4px;">
                {{ paymentRecords.length }}
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
                Multi-entry installments
              </div>
            </div>

            <div class="stat-card" style="border-left: 4px solid #8b5cf6; background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
              <div style="font-size: 11px; text-transform: uppercase; color: #8b5cf6; font-weight: 700;">Average Payment Value</div>
              <div style="font-size: 20px; font-weight: 800; color: #8b5cf6; margin-top: 4px;">
                {{ formatMoney(paymentSummary.average_payment) }}
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
                Per transaction
              </div>
            </div>

            <div class="stat-card" style="border-left: 4px solid var(--amber); background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
              <div style="font-size: 11px; text-transform: uppercase; color: var(--amber); font-weight: 700;">Brokers Paid</div>
              <div style="font-size: 20px; font-weight: 800; color: var(--amber); margin-top: 4px;">
                {{ paymentSummary.unique_brokers_count || 0 }}
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
                Distinct entities
              </div>
            </div>
          </div>

          <!-- Payment Modes Pills Breakdown -->
          <div v-if="paymentSummary.mode_breakdown && Object.keys(paymentSummary.mode_breakdown).length > 0" style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px;">
            <span style="font-size: 11px; font-weight: 700; color: var(--muted); align-self: center;">Mode Breakdown:</span>
            <span
              v-for="(info, mode) in paymentSummary.mode_breakdown"
              :key="mode"
              class="badge badge-purple"
              style="font-size: 11px; padding: 3px 8px;"
            >
              <strong>{{ mode }}</strong>: {{ formatMoney(info.amount) }} ({{ info.count }})
            </span>
          </div>

          <!-- Filter Bar with Period-Wise Selector -->
          <div class="register-filter-bar">
            <!-- Period-Wise Date Filter Component -->
            <div style="flex: 1 1 100%; margin-bottom: 6px;">
              <PeriodFilter
                :from-date="payFilters.from_date"
                :to-date="payFilters.to_date"
                @change="onPeriodChangePayment"
              />
            </div>

            <div class="form-group filter-broker">
              <label>Filter Broker</label>
              <TypeaheadSelect
                v-model="payFilters.broker"
                doctype="Brokers"
                placeholder="All Brokers..."
                @select="onPayBrokerFilter"
              />
            </div>

            <div class="form-group" style="min-width: 130px;">
              <label>Payment Mode</label>
              <select v-model="payFilters.payment_mode" @change="loadPaymentData">
                <option value="All">All Modes</option>
                <option value="Bank Transfer">Bank Transfer</option>
                <option value="Cheque">Cheque</option>
                <option value="Cash">Cash</option>
                <option value="RTGS / NEFT">RTGS / NEFT</option>
                <option value="UPI">UPI</option>
                <option value="Demand Draft">Demand Draft</option>
              </select>
            </div>

            <div class="form-group" style="min-width: 120px;">
              <label>Status</label>
              <select v-model="payFilters.status" @change="loadPaymentData">
                <option value="All">All Statuses</option>
                <option value="Submitted">Submitted</option>
                <option value="Draft">Draft</option>
                <option value="Cancelled">Cancelled</option>
              </select>
            </div>

            <div class="form-group filter-search" style="flex: 1;">
              <label>Instant Search (Payment ID / Voucher / Broker / Ref)</label>
              <input
                v-model="payFilters.query"
                type="text"
                placeholder="Search..."
                @input="loadPaymentData"
              />
            </div>

            <div class="filter-actions">
              <button type="button" class="btn btn-secondary btn-sm" @click="resetPayFilters">
                Reset
              </button>
            </div>
          </div>

          <!-- Payment Register Table -->
          <div class="register-table-wrapper">
            <table class="data-table register-data-table">
              <thead>
                <tr>
                  <th style="min-width: 95px;">Date</th>
                  <th style="min-width: 140px;">Payment ID</th>
                  <th style="min-width: 140px;">Purchase Voucher</th>
                  <th style="min-width: 180px;">Broker Name</th>
                  <th style="min-width: 140px;">Mode &amp; Reference</th>
                  <th style="min-width: 110px; text-align: right;">Voucher Total ({{ currencySymbol }})</th>
                  <th style="min-width: 110px; text-align: right;">This Payment ({{ currencySymbol }})</th>
                  <th style="min-width: 110px; text-align: right;">Total Paid So Far ({{ currencySymbol }})</th>
                  <th style="min-width: 110px; text-align: right;">Remaining Bal ({{ currencySymbol }})</th>
                  <th style="min-width: 80px; text-align: center;">Status</th>
                  <th style="min-width: 90px; text-align: center;">Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="paymentRecords.length === 0">
                  <td colspan="11" class="empty-cell">
                    No payment entries found matching criteria. Click "+ New Payment" to record.
                  </td>
                </tr>
                <tr v-for="r in paymentRecords" :key="r.name">
                  <td>{{ r.posting_date }}</td>
                  <td class="col-id">
                    <button
                      type="button"
                      class="btn-voucher-link"
                      @click="openVoucherDetail(r.name, 'Broker Payment Entry')"
                      title="Open Payment Voucher Details"
                    >
                      💳 {{ r.name }}
                    </button>
                  </td>
                  <td>
                    <button
                      type="button"
                      class="btn-voucher-link"
                      @click="openVoucherDetail(r.voucher_no, r.voucher_type || 'Broker Purchase Entry')"
                      title="Open Purchase Voucher Details"
                    >
                      🛒 {{ r.voucher_no }} ↗
                    </button>
                  </td>
                  <td>
                    <div style="font-weight: 600; color: var(--navy);">{{ r.broker_name || r.broker }}</div>
                  </td>
                  <td>
                    <span style="font-weight: 600;">{{ r.payment_mode || 'Bank Transfer' }}</span>
                    <span v-if="r.reference_no" style="display: block; font-size: 11px; color: var(--muted);">
                      Ref: {{ r.reference_no }}
                    </span>
                  </td>
                  <td class="text-right font-bold blue-text">
                    {{ formatMoney(r.voucher_total_amount) }}
                  </td>
                  <td class="text-right font-extrabold green-text" style="font-size: 13px;">
                    {{ formatMoney(r.amount) }}
                  </td>
                  <td class="text-right font-semibold">
                    {{ formatMoney(r.total_paid_after) }}
                  </td>
                  <td class="text-right font-bold" :style="{ color: r.balance_amount > 0 ? 'var(--amber)' : 'var(--green)' }">
                    {{ formatMoney(r.balance_amount) }}
                  </td>
                  <td style="text-align: center;">
                    <span
                      class="badge"
                      :class="r.status === 'Submitted' ? 'badge-green' : (r.status === 'Cancelled' ? 'badge-red' : 'badge-amber')"
                      style="font-size: 10px; padding: 2px 6px;"
                    >
                      {{ r.status }}
                    </span>
                  </td>
                  <td style="text-align: center;">
                    <button
                      type="button"
                      class="btn btn-sm btn-secondary"
                      style="font-size: 11px; padding: 2px 8px; font-weight: 700;"
                      @click="openVoucherLedger(r.voucher_no, r.voucher_type)"
                      title="View all multi-entries ledger for this voucher"
                    >
                      <span>👁️ Ledger</span>
                    </button>
                  </td>
                </tr>

                <!-- Totals row -->
                <tr v-if="paymentRecords.length > 0" class="register-overall-totals-row">
                  <td colspan="5" class="overall-totals-title">
                    Total ({{ paymentRecords.length }} Payments):
                  </td>
                  <td></td>
                  <td class="text-right overall-totals-val" style="color: #4ade80;">
                    {{ formatMoney(paymentSummary.total_payments_amount) }}
                  </td>
                  <td colspan="4"></td>
                </tr>
              </tbody>
            </table>
          </div>
        </template>

        <!-- ======================================================== -->
        <!-- VIEW 5: RECEIPT REGISTER (TRADE INFLOW AUDIT)            -->
        <!-- ======================================================== -->
        <template v-else-if="currentType === 'Receipt'">
          <!-- Subnav & Actions -->
          <div class="register-subnav-bar">
            <div style="font-size: 13px; font-weight: 800; color: var(--text); display: flex; align-items: center; gap: 8px;">
              <span>🧾 Broker Receipt Audit Register</span>
              <span class="badge badge-green">{{ receiptRecords.length }} Receipts</span>
            </div>

            <div class="register-top-actions">
              <div class="register-currency-toggle" title="Switch Register Currency View (USD / INR)">
                <span class="curr-toggle-label">Currency:</span>
                <div class="curr-pill-box">
                  <button
                    type="button"
                    class="btn btn-sm curr-select-btn"
                    :class="currencyMode === 'INR' ? 'btn-primary' : 'btn-secondary'"
                    @click="setCurrencyMode('INR')"
                  >
                    ₹ INR
                  </button>
                  <button
                    type="button"
                    class="btn btn-sm curr-select-btn"
                    :class="currencyMode === 'USD' ? 'btn-primary' : 'btn-secondary'"
                    @click="setCurrencyMode('USD')"
                  >
                    $ USD
                  </button>
                </div>
              </div>

              <router-link to="/receipt" class="btn btn-sm btn-success" style="font-weight: 700;">
                <span>+ New Receipt (F6)</span>
              </router-link>

              <button
                type="button"
                class="btn btn-sm btn-success"
                style="font-weight: 700; display: inline-flex; align-items: center; gap: 6px;"
                @click="exportReceiptCSV"
              >
                <span>📥 Export CSV</span>
              </button>

              <button
                type="button"
                class="btn btn-sm btn-secondary"
                @click="loadReceiptData"
                title="Reload Entries"
              >
                🔄 Refresh
              </button>
            </div>
          </div>

          <!-- KPI Summary Cards -->
          <div class="stats-grid" style="grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px;">
            <div class="stat-card" style="border-left: 4px solid var(--green); background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
              <div style="font-size: 11px; text-transform: uppercase; color: var(--green); font-weight: 700;">Total Received Amount</div>
              <div style="font-size: 20px; font-weight: 800; color: var(--text); margin-top: 4px;">
                {{ formatMoney(receiptSummary.total_receipts_amount) }}
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
                Across {{ receiptSummary.submitted_entries || 0 }} submitted entries
              </div>
            </div>

            <div class="stat-card" style="border-left: 4px solid var(--blue); background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
              <div style="font-size: 11px; text-transform: uppercase; color: var(--blue); font-weight: 700;">Total Receipt Entries</div>
              <div style="font-size: 20px; font-weight: 800; color: var(--blue); margin-top: 4px;">
                {{ receiptRecords.length }}
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
                Multi-entry collections
              </div>
            </div>

            <div class="stat-card" style="border-left: 4px solid #8b5cf6; background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
              <div style="font-size: 11px; text-transform: uppercase; color: #8b5cf6; font-weight: 700;">Average Receipt Value</div>
              <div style="font-size: 20px; font-weight: 800; color: #8b5cf6; margin-top: 4px;">
                {{ formatMoney(receiptSummary.average_receipt) }}
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
                Per collection
              </div>
            </div>

            <div class="stat-card" style="border-left: 4px solid var(--amber); background: var(--panel-soft); padding: 12px 16px; border-radius: 6px;">
              <div style="font-size: 11px; text-transform: uppercase; color: var(--amber); font-weight: 700;">Brokers Received</div>
              <div style="font-size: 20px; font-weight: 800; color: var(--amber); margin-top: 4px;">
                {{ receiptSummary.unique_brokers_count || 0 }}
              </div>
              <div style="font-size: 11px; color: var(--muted); margin-top: 2px;">
                Distinct entities
              </div>
            </div>
          </div>

          <!-- Receipt Modes Pills Breakdown -->
          <div v-if="receiptSummary.mode_breakdown && Object.keys(receiptSummary.mode_breakdown).length > 0" style="display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px;">
            <span style="font-size: 11px; font-weight: 700; color: var(--muted); align-self: center;">Mode Breakdown:</span>
            <span
              v-for="(info, mode) in receiptSummary.mode_breakdown"
              :key="mode"
              class="badge badge-purple"
              style="font-size: 11px; padding: 3px 8px;"
            >
              <strong>{{ mode }}</strong>: {{ formatMoney(info.amount) }} ({{ info.count }})
            </span>
          </div>

          <!-- Filter Bar with Period-Wise Selector -->
          <div class="register-filter-bar">
            <!-- Period-Wise Date Filter Component -->
            <div style="flex: 1 1 100%; margin-bottom: 6px;">
              <PeriodFilter
                :from-date="rcpFilters.from_date"
                :to-date="rcpFilters.to_date"
                @change="onPeriodChangeReceipt"
              />
            </div>

            <div class="form-group filter-broker">
              <label>Filter Broker</label>
              <TypeaheadSelect
                v-model="rcpFilters.broker"
                doctype="Brokers"
                placeholder="All Brokers..."
                :for-sales="1"
                @select="onRcpBrokerFilter"
              />
            </div>

            <div class="form-group" style="min-width: 130px;">
              <label>Payment Mode</label>
              <select v-model="rcpFilters.payment_mode" @change="loadReceiptData">
                <option value="All">All Modes</option>
                <option value="Bank Transfer">Bank Transfer</option>
                <option value="Cheque">Cheque</option>
                <option value="Cash">Cash</option>
                <option value="RTGS / NEFT">RTGS / NEFT</option>
                <option value="UPI">UPI</option>
                <option value="Demand Draft">Demand Draft</option>
              </select>
            </div>

            <div class="form-group" style="min-width: 120px;">
              <label>Status</label>
              <select v-model="rcpFilters.status" @change="loadReceiptData">
                <option value="All">All Statuses</option>
                <option value="Submitted">Submitted</option>
                <option value="Draft">Draft</option>
                <option value="Cancelled">Cancelled</option>
              </select>
            </div>

            <div class="form-group filter-search" style="flex: 1;">
              <label>Instant Search (Receipt ID / Voucher / Broker / Ref)</label>
              <input
                v-model="rcpFilters.query"
                type="text"
                placeholder="Search..."
                @input="loadReceiptData"
              />
            </div>

            <div class="filter-actions">
              <button type="button" class="btn btn-secondary btn-sm" @click="resetRcpFilters">
                Reset
              </button>
            </div>
          </div>

          <!-- Receipt Register Table -->
          <div class="register-table-wrapper">
            <table class="data-table register-data-table">
              <thead>
                <tr>
                  <th style="min-width: 95px;">Date</th>
                  <th style="min-width: 140px;">Receipt ID</th>
                  <th style="min-width: 140px;">Sell Voucher</th>
                  <th style="min-width: 180px;">Broker Name</th>
                  <th style="min-width: 140px;">Mode &amp; Reference</th>
                  <th style="min-width: 110px; text-align: right;">Voucher Total ({{ currencySymbol }})</th>
                  <th style="min-width: 110px; text-align: right;">This Receipt ({{ currencySymbol }})</th>
                  <th style="min-width: 110px; text-align: right;">Total Received ({{ currencySymbol }})</th>
                  <th style="min-width: 110px; text-align: right;">Remaining Bal ({{ currencySymbol }})</th>
                  <th style="min-width: 80px; text-align: center;">Status</th>
                  <th style="min-width: 90px; text-align: center;">Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr v-if="receiptRecords.length === 0">
                  <td colspan="11" class="empty-cell">
                    No receipt entries found matching criteria. Click "+ New Receipt" to record.
                  </td>
                </tr>
                <tr v-for="r in receiptRecords" :key="r.name">
                  <td>{{ r.posting_date }}</td>
                  <td class="col-id">
                    <button
                      type="button"
                      class="btn-voucher-link green-link"
                      @click="openVoucherDetail(r.name, 'Broker Receipt Entry')"
                      title="Open Receipt Voucher Details"
                    >
                      🧾 {{ r.name }}
                    </button>
                  </td>
                  <td>
                    <button
                      type="button"
                      class="btn-voucher-link green-link"
                      @click="openVoucherDetail(r.voucher_no, r.voucher_type || 'Broker Sales Entry')"
                      title="Open Sell Voucher Details"
                    >
                      🏷️ {{ r.voucher_no }} ↗
                    </button>
                  </td>
                  <td>
                    <div style="font-weight: 600; color: var(--navy);">{{ r.broker_name || r.broker }}</div>
                  </td>
                  <td>
                    <span style="font-weight: 600;">{{ r.payment_mode || 'Bank Transfer' }}</span>
                    <span v-if="r.reference_no" style="display: block; font-size: 11px; color: var(--muted);">
                      Ref: {{ r.reference_no }}
                    </span>
                  </td>
                  <td class="text-right font-bold blue-text">
                    {{ formatMoney(r.voucher_total_amount) }}
                  </td>
                  <td class="text-right font-extrabold green-text" style="font-size: 13px;">
                    {{ formatMoney(r.amount) }}
                  </td>
                  <td class="text-right font-semibold">
                    {{ formatMoney(r.total_paid_after) }}
                  </td>
                  <td class="text-right font-bold" :style="{ color: r.balance_amount > 0 ? 'var(--amber)' : 'var(--green)' }">
                    {{ formatMoney(r.balance_amount) }}
                  </td>
                  <td style="text-align: center;">
                    <span
                      class="badge"
                      :class="r.status === 'Submitted' ? 'badge-green' : (r.status === 'Cancelled' ? 'badge-red' : 'badge-amber')"
                      style="font-size: 10px; padding: 2px 6px;"
                    >
                      {{ r.status }}
                    </span>
                  </td>
                  <td style="text-align: center;">
                    <button
                      type="button"
                      class="btn btn-sm btn-secondary"
                      style="font-size: 11px; padding: 2px 8px; font-weight: 700;"
                      @click="openVoucherLedger(r.voucher_no, r.voucher_type)"
                      title="View all multi-entries ledger for this voucher"
                    >
                      <span>👁️ Ledger</span>
                    </button>
                  </td>
                </tr>

                <!-- Totals row -->
                <tr v-if="receiptRecords.length > 0" class="register-overall-totals-row">
                  <td colspan="5" class="overall-totals-title">
                    Total ({{ receiptRecords.length }} Receipts):
                  </td>
                  <td></td>
                  <td class="text-right overall-totals-val" style="color: #4ade80;">
                    {{ formatMoney(receiptSummary.total_receipts_amount) }}
                  </td>
                  <td colspan="4"></td>
                </tr>
              </tbody>
            </table>
          </div>
        </template>
      </div>
    </div>

    <!-- Right-side Gateway MenuPanel -->
    <MenuPanel
      section-title="Registers Menu"
      :items="menuItems"
      :active-index="currentType === 'SalesOutstanding' ? 1 : (currentType === 'ItemWise' ? 2 : (currentType === 'Purchase' ? 3 : (currentType === 'Sell' || currentType === 'Sales' ? 4 : (currentType === 'Payment' ? 5 : 6))))"
      @select="handleSelect"
    />

    <!-- Quick Settlement Modal -->
    <div v-if="isSettleModalOpen" class="modal-overlay" @click.self="isSettleModalOpen = false">
      <div class="modal-box" style="width: 480px; padding: 22px;">
        <div style="font-weight: 700; font-size: 16px; color: var(--navy); margin-bottom: 8px; display: flex; align-items: center; gap: 8px;">
          <span>⚡</span>
          <span>Record Settlement for {{ activeVoucher?.name }}</span>
        </div>
        <p style="font-size: 12.5px; color: var(--muted); margin-bottom: 16px;">
          Broker: <strong>{{ activeVoucher?.broker_name || activeVoucher?.broker }}</strong> · Commodity: <strong>{{ cleanItemText(activeVoucher?.item_name || activeVoucher?.item) }}</strong>
        </p>

        <!-- Current Status Breakdown -->
        <div style="background: var(--panel-soft); padding: 12px 14px; border-radius: 6px; border: 1px solid var(--line); margin-bottom: 16px; font-size: 12.5px; display: grid; grid-template-columns: 1fr 1fr; gap: 8px;">
          <div>Total Trade Amount: <strong>₹{{ formatCurrency(activeVoucher?.trade_amount) }}</strong></div>
          <div>Trade Outstanding: <strong style="color: var(--navy);">₹{{ formatCurrency(activeVoucher?.outstanding_amount) }}</strong></div>
          <div>Total Brokerage: <strong>₹{{ formatCurrency(activeVoucher?.brokerage_amount) }}</strong></div>
          <div>Brokerage Outstanding: <strong style="color: #d97706;">₹{{ formatCurrency(activeVoucher?.outstanding_brokerage) }}</strong></div>
        </div>

        <div class="form-grid" style="grid-template-columns: 1fr 1fr; margin-bottom: 14px;">
          <div class="form-group">
            <label>Settled Trade Amount (₹)</label>
            <input v-model.number="settleForm.settled_trade_amount" type="number" step="0.01" />
          </div>
          <div class="form-group">
            <label>Settled Brokerage (₹)</label>
            <input v-model.number="settleForm.settled_brokerage" type="number" step="0.01" />
          </div>
        </div>

        <div class="form-group" style="margin-bottom: 18px;">
          <label>Settlement Notes / Bank Particulars</label>
          <input v-model="settleForm.remarks" type="text" placeholder="e.g. Paid in full via Bank Transfer / Cash" />
        </div>

        <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--line); padding-top: 14px;">
          <button
            type="button"
            class="btn btn-sm btn-success"
            style="font-weight: 700;"
            @click="submitQuickSettle(true)"
          >
            ⚡ Mark 100% Full Settled
          </button>

          <div style="display: flex; gap: 8px;">
            <button type="button" class="btn btn-secondary btn-sm" @click="isSettleModalOpen = false">
              Cancel (Esc)
            </button>
            <button type="button" class="btn btn-primary btn-sm" @click="submitQuickSettle(false)">
              Save Settlement
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Multi-Entries Installment Ledger Modal -->
    <VoucherMultiEntriesModal
      :is-open="isLedgerModalOpen"
      :voucher-no="selectedLedgerVoucherNo"
      :voucher-type="selectedLedgerVoucherType"
      @close="isLedgerModalOpen = false"
      @payment-created="onLedgerPaymentCreated"
    />

    <!-- Voucher Detail Viewer Modal -->
    <VoucherDetailModal
      :is-open="isVoucherDetailModalOpen"
      :voucher-no="selectedVoucherDetailNo"
      :voucher-type="selectedVoucherDetailType"
      @close="isVoucherDetailModalOpen = false"
    />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useFrappeApi } from '../composables/useFrappeApi'
import { showToast } from '../composables/useKeyboardEngine'
import { useDollarRate, currencyMode, dollarState, setCurrencyMode } from '../composables/useDollarRate'
import TypeaheadSelect from '../components/TypeaheadSelect.vue'
import MenuPanel from '../components/common/MenuPanel.vue'
import VoucherMultiEntriesModal from '../components/VoucherMultiEntriesModal.vue'
import VoucherDetailModal from '../components/VoucherDetailModal.vue'
import PeriodFilter from '../components/common/PeriodFilter.vue'

const route = useRoute()
const router = useRouter()
const {
  getEntries,
  searchEntities,
  getSalesOutstandingRegister,
  settleSalesEntry,
  getItemWiseRegister,
  getPaymentRegister,
  getReceiptRegister,
} = useFrappeApi()
const { toUsd, toInr, formatUsd } = useDollarRate()

const currencySymbol = computed(() => (currencyMode.value === 'USD' ? '$' : '₹'))

const formatMoney = (val, forceCurrency = null) => {
  const mode = forceCurrency || currencyMode.value
  const n = Number(val) || 0
  if (mode === 'USD') {
    return `$ ${formatUsd(toUsd(n))}`
  }
  return `₹ ${formatCurrency(n)}`
}

// Current register type: 'Purchase' | 'Sell' | 'ItemWise' | 'SalesOutstanding'
const currentType = ref('Purchase')

// Data cleaning & group extraction helpers
const cleanItemText = (val) => {
  if (!val) return ''
  return String(val).replace(/\s*\(\+\d+\s*more\)/gi, '').trim()
}

const getStockGroups = (r) => {
  if (!r) return []
  const list = []

  // Check child items first
  if (r.items && Array.isArray(r.items) && r.items.length > 0) {
    r.items.forEach((it) => {
      if (it && it.stock_group) {
        const cleaned = cleanItemText(it.stock_group)
        cleaned.split(',').forEach((sub) => {
          const s = sub.trim()
          if (s && !list.includes(s)) list.push(s)
        })
      }
    })
  }

  // Check stock_groups_list from API
  if (r.stock_groups_list && Array.isArray(r.stock_groups_list)) {
    r.stock_groups_list.forEach((g) => {
      if (g) {
        const cleaned = cleanItemText(g)
        cleaned.split(',').forEach((sub) => {
          const s = sub.trim()
          if (s && !list.includes(s)) list.push(s)
        })
      }
    })
  }

  // Fallback to parent stock_group field
  if (list.length === 0 && r.stock_group) {
    const cleaned = cleanItemText(r.stock_group)
    cleaned.split(',').forEach((sub) => {
      const s = sub.trim()
      if (s && !list.includes(s)) list.push(s)
    })
  }

  return list
}

// Standard Purchase & Sales state
const records = ref([])
const summary = reactive({
  total_count: 0,
  total_trade: 0,
  total_brokerage: 0,
  total_qty: 0,
  total_bags: 0,
  total_gst: 0,
  total_grand: 0,
})

const filters = reactive({
  from_date: '',
  to_date: '',
  broker: '',
  broker_name: '',
})

// Sub-mode for Purchase & Sales Registers: 'detailed' (14-column broker-grouped) | 'voucher_summary'
const registerViewMode = ref('detailed')
const searchQuery = ref('')

const formatBrokerageMethod = (method) => {
  if (!method) return ''
  const m = String(method).toLowerCase()
  if (m.includes('percent')) return '% on Bill'
  if (m.includes('quintal') || m.includes('qtl')) return 'Per Qntl'
  if (m.includes('bag')) return 'Per Bag'
  return method
}

// Compute broker-grouped records and item lines matching reference register architecture
const groupedBrokerRecords = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()

  const filtered = records.value.filter((r) => {
    if (!query) return true
    const invNo = String(r.name || '').toLowerCase()
    const refNo = String(r.ref_no || '').toLowerCase()
    const partyName = String(r.party_name || '').toLowerCase()
    const brokerName = String(r.broker_name || r.broker || '').toLowerCase()
    const itemMatch = (r.items || []).some(
      (it) =>
        String(it.item_name || it.item || '').toLowerCase().includes(query) ||
        String(it.stock_group || '').toLowerCase().includes(query)
    )
    return (
      invNo.includes(query) ||
      refNo.includes(query) ||
      partyName.includes(query) ||
      brokerName.includes(query) ||
      itemMatch
    )
  })

  const groupsMap = new Map()

  filtered.forEach((r) => {
    const brokerKey = r.broker || '__direct__'
    const brokerTitle = r.broker_name
      ? `${r.broker_name}${r.broker && r.broker !== r.broker_name ? ' (' + r.broker + ')' : ''}`
      : (r.broker || 'Direct / No Broker')

    if (!groupsMap.has(brokerKey)) {
      groupsMap.set(brokerKey, {
        broker_key: brokerKey,
        broker_title: brokerTitle,
        broker_name: r.broker_name || r.broker || 'Direct Party',
        vouchers: [],
        lines: [],
        totals: {
          pkgs: 0,
          weight: 0,
          taxable: 0,
          tax: 0,
          total: 0,
          brokerage: 0,
        },
      })
    }

    const grp = groupsMap.get(brokerKey)
    grp.vouchers.push(r)

    const childItems =
      r.items && Array.isArray(r.items) && r.items.length > 0
        ? r.items
        : [
            {
              item: r.item,
              item_name: r.item_name || r.item,
              stock_group: r.stock_group,
              bags: r.bags || 0,
              quantity: r.quantity || 0,
              rate: r.rate || 0,
              trade_amount: r.trade_amount || 0,
              total_gst_amount: r.total_gst_amount || 0,
              grand_total: r.grand_total || r.trade_amount || 0,
              brokerage_rate: r.brokerage_rate || 0,
              brokerage_method: r.brokerage_method || 'Percentage',
              brokerage_amount: r.brokerage_amount || 0,
            },
          ]

    childItems.forEach((it) => {
      const bags = Number(it.bags) || 0
      const qty = Number(it.quantity) || 0
      const rate = Number(it.rate) || 0
      const taxable = Number(it.trade_amount) || 0
      const tax = Number(it.total_gst_amount) || 0
      const total = Number(it.grand_total) || (taxable + tax) || 0
      const brkRate = Number(it.brokerage_rate) || 0
      const brkMethod = it.brokerage_method || 'Percentage'
      const brkAmt = Number(it.brokerage_amount) || 0

      const line = {
        ref_no: r.ref_no || '',
        inv_no: r.name,
        posting_date: r.posting_date,
        party_name: r.party_name || r.broker_name || r.broker || 'Direct Party',
        item_name: it.item_name || it.item,
        item_code: it.item,
        stock_group: it.stock_group,
        hsn_code: it.hsn_code,
        bags,
        quantity: qty,
        rate,
        taxable_amt: taxable,
        tax_amt: tax,
        total_amt: total,
        brokerage_rate: brkRate,
        brokerage_method: brkMethod,
        brokerage_amt: brkAmt,
        status: r.status || 'Submitted',
      }

      grp.lines.push(line)
      grp.totals.pkgs += bags
      grp.totals.weight += qty
      grp.totals.taxable += taxable
      grp.totals.tax += tax
      grp.totals.total += total
      grp.totals.brokerage += brkAmt
    })
  })

  return Array.from(groupsMap.values())
})

// Overall Totals computed across all displayed groups
const overallTotals = computed(() => {
  let pkgs = 0
  let weight = 0
  let taxable = 0
  let tax = 0
  let total = 0
  let brokerage = 0
  let vouchersCount = 0

  groupedBrokerRecords.value.forEach((grp) => {
    pkgs += grp.totals.pkgs
    weight += grp.totals.weight
    taxable += grp.totals.taxable
    tax += grp.totals.tax
    total += grp.totals.total
    brokerage += grp.totals.brokerage
    vouchersCount += grp.vouchers.length
  })

  return {
    pkgs: Math.round(pkgs * 100) / 100,
    weight: Math.round(weight * 100) / 100,
    taxable: Math.round(taxable * 100) / 100,
    tax: Math.round(tax * 100) / 100,
    total: Math.round(total * 100) / 100,
    brokerage: Math.round(brokerage * 100) / 100,
    vouchersCount,
  }
})

// Consolidated voucher summary list
const voucherSummaryList = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()
  return records.value
    .filter((r) => {
      if (!query) return true
      const invNo = String(r.name || '').toLowerCase()
      const refNo = String(r.ref_no || '').toLowerCase()
      const partyName = String(r.party_name || '').toLowerCase()
      const brokerName = String(r.broker_name || r.broker || '').toLowerCase()
      return (
        invNo.includes(query) ||
        refNo.includes(query) ||
        partyName.includes(query) ||
        brokerName.includes(query)
      )
    })
    .map((r) => {
      const taxable = Number(r.trade_amount) || 0
      const gst = Number(r.total_gst_amount) || 0
      const total = Number(r.grand_total) || (taxable + gst) || 0
      const settled = Number(r.settled_amount) || 0
      const outstanding = r.outstanding_amount !== undefined && r.outstanding_amount !== null
        ? Number(r.outstanding_amount)
        : Math.max(0, total - settled)

      return {
        date: r.posting_date,
        voucher_no: r.name,
        party_name: r.party_name || r.broker_name || r.broker || 'Direct Party',
        broker_name: r.broker_name || r.broker || '—',
        taxable_amount: taxable,
        gst_amount: gst,
        total_amount: total,
        settled_amount: settled,
        outstanding_amount: outstanding,
        settlement_status: r.settlement_status || (settled >= total && total > 0 ? 'Settled' : (settled > 0 ? 'Partially Settled' : 'Pending')),
        payment_entries_count: r.payment_entries_count || 0,
        brokerage_amount: Number(r.brokerage_amount) || 0,
        status: r.status || 'Submitted',
      }
    })
})

// Export CSV matching exact reference structure
const exportRegisterCSV = () => {
  const rows = []

  // Top header row matching exact reference format
  rows.push([
    'Ref No',
    'Inv No',
    'Date',
    'Party Name',
    'Item Name',
    'No of Pkgs',
    'Weight in Qtls.',
    'Rate per qtls',
    'Taxable Amt',
    'Tax Amt',
    'Total Amt',
    'Brokerage Rate',
    'Per qtl/Bag %',
    'Brokerage Amt',
  ])

  // Empty separator
  rows.push(['', '', '', '', '', '', '', '', '', '', '', '', '', ''])

  // Broker groups and line items
  groupedBrokerRecords.value.forEach((grp) => {
    // Broker header row
    if (grp.broker_key !== '__direct__' || grp.broker_title) {
      rows.push(['', '', '', `${grp.broker_name} -Broker`, '', '', '', '', '', '', '', '', '', ''])
    }

    // Line items
    grp.lines.forEach((l) => {
      rows.push([
        l.ref_no || '',
        l.inv_no,
        l.posting_date,
        l.party_name,
        cleanItemText(l.item_name),
        l.bags ? l.bags : '',
        l.quantity,
        l.rate,
        l.taxable_amt,
        l.tax_amt ? l.tax_amt : '',
        l.total_amt,
        l.brokerage_rate,
        formatBrokerageMethod(l.brokerage_method),
        l.brokerage_amt ? l.brokerage_amt : '',
      ])
    })

    // Totals row for this broker
    rows.push([
      '',
      '',
      '',
      'Totals',
      '',
      grp.totals.pkgs ? grp.totals.pkgs : '',
      grp.totals.weight,
      '',
      grp.totals.taxable,
      grp.totals.tax ? grp.totals.tax : '',
      grp.totals.total,
      '',
      '',
      grp.totals.brokerage ? grp.totals.brokerage : '',
    ])
  })

  // Secondary Voucher Summary Section matching reference file
  rows.push([])
  rows.push(['Voucher Date', 'Voucher No.', 'PartyName', 'Taxable Amount', 'GST Amount', 'Total Amount', 'Brokerage Amount'])
  voucherSummaryList.value.forEach((v) => {
    rows.push([
      v.date,
      v.voucher_no,
      v.party_name,
      v.taxable_amount,
      v.gst_amount ? v.gst_amount : '',
      v.total_amount,
      v.brokerage_amount ? v.brokerage_amount : '',
    ])
  })

  const csvContent = rows
    .map((r) =>
      r
        .map((cell) => {
          const str = cell === null || cell === undefined ? '' : String(cell)
          if (str.includes(',') || str.includes('"') || str.includes('\n')) {
            return `"${str.replace(/"/g, '""')}"`
          }
          return str
        })
        .join(',')
    )
    .join('\r\n')

  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.setAttribute('href', url)
  const regDateStr = filters.from_date && filters.to_date
    ? `${filters.from_date}_to_${filters.to_date}`
    : new Date().toISOString().split('T')[0]
  const filename = `${currentType.value}_Register_${regDateStr}.csv`
  link.setAttribute('download', filename)
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
  showToast(`📥 Exported ${filename}`)
}

// Item-Wise Register state
const itemRecords = ref([])
const expandedItems = reactive({})
const itemSummary = reactive({
  total_items: 0,
  total_purchase_qty: 0,
  total_purchase_trade: 0,
  total_purchase_brokerage: 0,
  total_sales_qty: 0,
  total_sales_trade: 0,
  total_sales_brokerage: 0,
  overall_trade: 0,
  overall_brokerage: 0,
  total_vouchers: 0,
})

const itemFilters = reactive({
  from_date: '',
  to_date: '',
  broker: '',
  broker_name: '',
})

const toggleItemExpand = (itemCode) => {
  expandedItems[itemCode] = !expandedItems[itemCode]
}

const onItemBrokerFilter = (b) => {
  itemFilters.broker = b ? (b.id || b.name) : ''
  itemFilters.broker_name = b ? (b.label || b.name) : ''
  loadItemWiseData()
}

const resetItemFilters = () => {
  itemFilters.from_date = ''
  itemFilters.to_date = ''
  itemFilters.broker = ''
  itemFilters.broker_name = ''
  if (syncPeriodAcrossTabs.value) {
    syncAllRegisterDates('', '')
  }
  loadItemWiseData()
}

const loadItemWiseData = async () => {
  try {
    const res = await getItemWiseRegister({
      from_date: itemFilters.from_date || undefined,
      to_date: itemFilters.to_date || undefined,
      broker: itemFilters.broker || undefined,
    })
    itemRecords.value = res.items || []
    if (res.summary) {
      Object.assign(itemSummary, res.summary)
    }
  } catch (e) {
    console.error('Failed to load item-wise register:', e)
  }
}

// Sales Outstanding Register state
const outstandingSubTab = ref('brokers')
const outRecords = ref([])
const brokerSummary = ref([])
const expandedBrokers = reactive({})
const outSummary = reactive({
  total_vouchers: 0,
  pending_vouchers: 0,
  settled_vouchers: 0,
  total_trade_volume: 0,
  total_trade_outstanding: 0,
  total_brokerage: 0,
  total_brokerage_outstanding: 0,
  total_brokerage_settled: 0,
  total_qty: 0,
  total_bags: 0,
  total_brokers: 0,
  brokers_with_dues: 0,
  ageing_summary: {
    '0-7 Days': { count: 0, trade_amount: 0, brokerage: 0 },
    '8-15 Days': { count: 0, trade_amount: 0, brokerage: 0 },
    '16-30 Days': { count: 0, trade_amount: 0, brokerage: 0 },
    '30+ Days': { count: 0, trade_amount: 0, brokerage: 0 },
  },
})

const outFilters = reactive({
  from_date: '',
  to_date: '',
  broker: '',
  broker_name: '',
  settlement_status: 'All',
  query: '',
})

// Quick Settlement Modal
const isSettleModalOpen = ref(false)
const activeVoucher = ref(null)
const settleForm = reactive({
  settled_trade_amount: 0,
  settled_brokerage: 0,
  remarks: '',
})

const toggleBrokerExpand = (brokerId) => {
  expandedBrokers[brokerId] = !expandedBrokers[brokerId]
}

const openSettleModal = (v) => {
  activeVoucher.value = v
  settleForm.settled_trade_amount = v.trade_amount
  settleForm.settled_brokerage = v.brokerage_amount
  settleForm.remarks = ''
  isSettleModalOpen.value = true
}

const submitQuickSettle = async (isFull = false) => {
  if (!activeVoucher.value) return
  try {
    const res = await settleSalesEntry({
      voucher_id: activeVoucher.value.name,
      settled_trade_amount: isFull ? activeVoucher.value.trade_amount : settleForm.settled_trade_amount,
      settled_brokerage: isFull ? activeVoucher.value.brokerage_amount : settleForm.settled_brokerage,
      remarks: settleForm.remarks || (isFull ? 'Marked 100% full settled' : 'Settlement recorded'),
      mark_full: isFull ? 1 : 0,
    })
    isSettleModalOpen.value = false
    showToast(`✅ ${res.name} settlement recorded (${res.settlement_status})`)
    loadSalesOutstanding()
  } catch (e) {
    showToast('Failed to settle voucher: ' + e.message)
  }
}

const switchType = (type) => {
  currentType.value = type
  router.replace({ query: { type } })
  if (type === 'SalesOutstanding') {
    loadSalesOutstanding()
  } else if (type === 'ItemWise') {
    loadItemWiseData()
  } else if (type === 'Payment') {
    loadPaymentData()
  } else if (type === 'Receipt') {
    loadReceiptData()
  } else {
    loadData()
  }
}

// Period synchronization across registers
const syncPeriodAcrossTabs = ref(true)

const syncAllRegisterDates = (fromDate, toDate) => {
  filters.from_date = fromDate
  filters.to_date = toDate
  itemFilters.from_date = fromDate
  itemFilters.to_date = toDate
  outFilters.from_date = fromDate
  outFilters.to_date = toDate
  payFilters.from_date = fromDate
  payFilters.to_date = toDate
  rcpFilters.from_date = fromDate
  rcpFilters.to_date = toDate
}

const onPeriodChangePurchaseSales = ({ fromDate, toDate }) => {
  filters.from_date = fromDate
  filters.to_date = toDate
  if (syncPeriodAcrossTabs.value) {
    syncAllRegisterDates(fromDate, toDate)
  }
  loadData()
}

const onPeriodChangeItemWise = ({ fromDate, toDate }) => {
  itemFilters.from_date = fromDate
  itemFilters.to_date = toDate
  if (syncPeriodAcrossTabs.value) {
    syncAllRegisterDates(fromDate, toDate)
  }
  loadItemWiseData()
}

const onPeriodChangeSalesOutstanding = ({ fromDate, toDate }) => {
  outFilters.from_date = fromDate
  outFilters.to_date = toDate
  if (syncPeriodAcrossTabs.value) {
    syncAllRegisterDates(fromDate, toDate)
  }
  loadSalesOutstanding()
}

const onPeriodChangePayment = ({ fromDate, toDate }) => {
  payFilters.from_date = fromDate
  payFilters.to_date = toDate
  if (syncPeriodAcrossTabs.value) {
    syncAllRegisterDates(fromDate, toDate)
  }
  loadPaymentData()
}

const onPeriodChangeReceipt = ({ fromDate, toDate }) => {
  rcpFilters.from_date = fromDate
  rcpFilters.to_date = toDate
  if (syncPeriodAcrossTabs.value) {
    syncAllRegisterDates(fromDate, toDate)
  }
  loadReceiptData()
}

const searchBrokers = async (q) => {
  return await searchEntities('Brokers', q)
}

const searchSellBrokers = async (q) => {
  return await searchEntities('Brokers', q, { for_sales: 1 })
}

const onBrokerFilter = (b) => {
  filters.broker = b ? (b.id || b.name) : ''
  filters.broker_name = b ? (b.label || b.name) : ''
  loadData()
}

const onOutBrokerFilter = (b) => {
  outFilters.broker = b ? (b.id || b.name) : ''
  outFilters.broker_name = b ? (b.label || b.name) : ''
  loadSalesOutstanding()
}

const resetFilters = () => {
  filters.from_date = ''
  filters.to_date = ''
  filters.broker = ''
  filters.broker_name = ''
  searchQuery.value = ''
  if (syncPeriodAcrossTabs.value) {
    syncAllRegisterDates('', '')
  }
  loadData()
}

const resetOutFilters = () => {
  outFilters.from_date = ''
  outFilters.to_date = ''
  outFilters.broker = ''
  outFilters.broker_name = ''
  outFilters.settlement_status = 'All'
  outFilters.query = ''
  if (syncPeriodAcrossTabs.value) {
    syncAllRegisterDates('', '')
  }
  loadSalesOutstanding()
}

// Load standard Purchase or Sales register entries
const loadData = async () => {
  try {
    const entryTypeParam = (currentType.value === 'Sell' || currentType.value === 'Sales') ? 'Sell' : 'Purchase'
    const res = await getEntries(entryTypeParam, {
      from_date: filters.from_date || undefined,
      to_date: filters.to_date || undefined,
      broker: filters.broker || undefined,
    })
    records.value = res.records || []
    summary.total_count = res.total_count || 0
    summary.total_trade = res.total_trade || 0
    summary.total_brokerage = res.total_brokerage || 0
    summary.total_qty = res.total_qty || 0
    summary.total_bags = res.total_bags || 0
    summary.total_gst = res.total_gst || 0
    summary.total_grand = res.total_grand || 0
  } catch (e) {
    console.error('Failed to load register entries:', e)
  }
}

// Load dedicated Sales Outstanding Register
const loadSalesOutstanding = async () => {
  try {
    const res = await getSalesOutstandingRegister({
      from_date: outFilters.from_date || undefined,
      to_date: outFilters.to_date || undefined,
      broker: outFilters.broker || undefined,
      settlement_status: outFilters.settlement_status !== 'All' ? outFilters.settlement_status : undefined,
      query: outFilters.query || undefined,
    })
    outRecords.value = res.records || []
    brokerSummary.value = res.broker_summary || []
    if (res.summary) {
      Object.assign(outSummary, res.summary)
    }
  } catch (e) {
    console.error('Failed to load sales outstandings:', e)
  }
}

const formatCurrency = (val) => {
  const n = Number(val) || 0
  return n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const formatNumber = (val) => {
  const n = Number(val) || 0
  return n.toLocaleString('en-IN', { minimumFractionDigits: 0, maximumFractionDigits: 2 })
}

// -------------------------------------------------------------
// Voucher Detail Modal State & Handlers
// -------------------------------------------------------------
const isVoucherDetailModalOpen = ref(false)
const selectedVoucherDetailNo = ref('')
const selectedVoucherDetailType = ref('')

const openVoucherDetail = (voucherNo, voucherType = '') => {
  if (!voucherNo) return
  selectedVoucherDetailNo.value = voucherNo
  selectedVoucherDetailType.value = voucherType || ''
  isVoucherDetailModalOpen.value = true
}

// -------------------------------------------------------------
// Multi-Entries Ledger Modal State & Handlers
// -------------------------------------------------------------
const isLedgerModalOpen = ref(false)
const selectedLedgerVoucherNo = ref('')
const selectedLedgerVoucherType = ref('Broker Purchase Entry')

const openVoucherLedger = (voucherNo, voucherType) => {
  selectedLedgerVoucherNo.value = voucherNo
  selectedLedgerVoucherType.value =
    voucherType ||
    (currentType.value === 'Sell' || currentType.value === 'Sales' || currentType.value === 'Receipt'
      ? 'Broker Sales Entry'
      : 'Broker Purchase Entry')
  isLedgerModalOpen.value = true
}

const onLedgerPaymentCreated = () => {
  if (currentType.value === 'Payment') {
    loadPaymentData()
  } else if (currentType.value === 'Receipt') {
    loadReceiptData()
  } else if (currentType.value === 'SalesOutstanding') {
    loadSalesOutstanding()
  } else {
    loadData()
  }
}

// -------------------------------------------------------------
// Payment Register State & Handlers
// -------------------------------------------------------------
const paymentRecords = ref([])
const paymentSummary = reactive({
  total_payments_amount: 0,
  submitted_entries: 0,
  average_payment: 0,
  unique_brokers_count: 0,
  mode_breakdown: {},
})

const payFilters = reactive({
  from_date: '',
  to_date: '',
  broker: '',
  broker_name: '',
  payment_mode: 'All',
  status: 'All',
  query: '',
})

const onPayBrokerFilter = (b) => {
  payFilters.broker = b ? (b.id || b.name) : ''
  payFilters.broker_name = b ? (b.label || b.name) : ''
  loadPaymentData()
}

const resetPayFilters = () => {
  payFilters.from_date = ''
  payFilters.to_date = ''
  payFilters.broker = ''
  payFilters.broker_name = ''
  payFilters.payment_mode = 'All'
  payFilters.status = 'All'
  payFilters.query = ''
  if (syncPeriodAcrossTabs.value) {
    syncAllRegisterDates('', '')
  }
  loadPaymentData()
}

const loadPaymentData = async () => {
  try {
    const res = await getPaymentRegister({
      from_date: payFilters.from_date || undefined,
      to_date: payFilters.to_date || undefined,
      broker: payFilters.broker || undefined,
      payment_mode: payFilters.payment_mode !== 'All' ? payFilters.payment_mode : undefined,
      status: payFilters.status !== 'All' ? payFilters.status : undefined,
      query: payFilters.query || undefined,
    })
    paymentRecords.value = res.records || []
    if (res.summary) {
      Object.assign(paymentSummary, res.summary)
    }
  } catch (e) {
    console.error('Failed to load payment register:', e)
  }
}

const exportPaymentCSV = () => {
  const rows = [
    [
      'Date',
      'Payment ID',
      'Voucher Type',
      'Purchase Voucher',
      'Broker Name',
      'Payment Mode',
      'Reference No',
      'Voucher Total',
      'Payment Amount',
      'Total Paid So Far',
      'Remaining Balance',
      'Status',
    ],
  ]
  paymentRecords.value.forEach((r) => {
    rows.push([
      r.posting_date || '',
      r.name || '',
      r.voucher_type || '',
      r.voucher_no || '',
      r.broker_name || r.broker || '',
      r.payment_mode || '',
      r.reference_no || '',
      r.voucher_total_amount || 0,
      r.amount || 0,
      r.total_paid_after || 0,
      r.balance_amount || 0,
      r.status || 'Submitted',
    ])
  })
  const dateStr = payFilters.from_date && payFilters.to_date
    ? `${payFilters.from_date}_to_${payFilters.to_date}`
    : new Date().toISOString().split('T')[0]
  downloadCSV(rows, `Payment_Register_${dateStr}.csv`)
}

const exportItemWiseCSV = () => {
  const rows = [
    [
      'Commodity / Item',
      'Item Code',
      'Stock Group',
      'Purchase Qty (Qtl)',
      'Purchase Trade Amount',
      'Purchase Brokerage',
      'Sales Qty (Qtl)',
      'Sales Trade Amount',
      'Sales Brokerage',
      'Net Qty (Qtl)',
      'Total Trade Volume',
      'Total Brokerage',
    ],
  ]
  itemRecords.value.forEach((r) => {
    rows.push([
      r.item_name || '',
      r.item_code || '',
      r.stock_group || '',
      r.purchase_qty || 0,
      r.purchase_trade || 0,
      r.purchase_brokerage || 0,
      r.sales_qty || 0,
      r.sales_trade || 0,
      r.sales_brokerage || 0,
      r.net_qty || 0,
      r.total_trade || 0,
      r.total_brokerage || 0,
    ])
  })
  const dateStr = itemFilters.from_date && itemFilters.to_date
    ? `${itemFilters.from_date}_to_${itemFilters.to_date}`
    : 'AllTime'
  downloadCSV(rows, `ItemWise_Register_${dateStr}.csv`)
}

const exportOutstandingCSV = () => {
  const rows = [
    [
      'Voucher No',
      'Date',
      'Broker Name',
      'Broker ID',
      'Commodity / Item',
      'Quantity (Qtl)',
      'Bags',
      'Grand Total',
      'Settled Amount',
      'Outstanding Amount',
      'Brokerage Amount',
      'Settled Brokerage',
      'Outstanding Brokerage',
      'Settlement Status',
    ],
  ]
  outRecords.value.forEach((r) => {
    rows.push([
      r.name || '',
      r.posting_date || '',
      r.broker_name || '',
      r.broker || '',
      r.item_name || r.item || '',
      r.quantity || 0,
      r.bags || 0,
      r.grand_total || r.trade_amount || 0,
      r.settled_amount || 0,
      r.outstanding_amount || 0,
      r.brokerage_amount || 0,
      r.settled_brokerage || 0,
      r.outstanding_brokerage || 0,
      r.settlement_status || 'Pending',
    ])
  })
  const dateStr = outFilters.from_date && outFilters.to_date
    ? `${outFilters.from_date}_to_${outFilters.to_date}`
    : 'AllTime'
  downloadCSV(rows, `Sales_Outstanding_Register_${dateStr}.csv`)
}

// -------------------------------------------------------------
// Receipt Register State & Handlers
// -------------------------------------------------------------
const receiptRecords = ref([])
const receiptSummary = reactive({
  total_receipts_amount: 0,
  submitted_entries: 0,
  average_receipt: 0,
  unique_brokers_count: 0,
  mode_breakdown: {},
})

const rcpFilters = reactive({
  from_date: '',
  to_date: '',
  broker: '',
  broker_name: '',
  payment_mode: 'All',
  status: 'All',
  query: '',
})

const onRcpBrokerFilter = (b) => {
  rcpFilters.broker = b ? (b.id || b.name) : ''
  rcpFilters.broker_name = b ? (b.label || b.name) : ''
  loadReceiptData()
}

const resetRcpFilters = () => {
  rcpFilters.from_date = ''
  rcpFilters.to_date = ''
  rcpFilters.broker = ''
  rcpFilters.broker_name = ''
  rcpFilters.payment_mode = 'All'
  rcpFilters.status = 'All'
  rcpFilters.query = ''
  if (syncPeriodAcrossTabs.value) {
    syncAllRegisterDates('', '')
  }
  loadReceiptData()
}

const loadReceiptData = async () => {
  try {
    const res = await getReceiptRegister({
      from_date: rcpFilters.from_date || undefined,
      to_date: rcpFilters.to_date || undefined,
      broker: rcpFilters.broker || undefined,
      payment_mode: rcpFilters.payment_mode !== 'All' ? rcpFilters.payment_mode : undefined,
      status: rcpFilters.status !== 'All' ? rcpFilters.status : undefined,
      query: rcpFilters.query || undefined,
    })
    receiptRecords.value = res.records || []
    if (res.summary) {
      Object.assign(receiptSummary, res.summary)
    }
  } catch (e) {
    console.error('Failed to load receipt register:', e)
  }
}

const exportReceiptCSV = () => {
  const rows = [
    [
      'Date',
      'Receipt ID',
      'Voucher Type',
      'Sell Voucher',
      'Broker Name',
      'Payment Mode',
      'Reference No',
      'Voucher Total',
      'Receipt Amount',
      'Total Received So Far',
      'Remaining Balance',
      'Status',
    ],
  ]
  receiptRecords.value.forEach((r) => {
    rows.push([
      r.posting_date || '',
      r.name || '',
      r.voucher_type || '',
      r.voucher_no || '',
      r.broker_name || r.broker || '',
      r.payment_mode || '',
      r.reference_no || '',
      r.voucher_total_amount || 0,
      r.amount || 0,
      r.total_paid_after || 0,
      r.balance_amount || 0,
      r.status || 'Submitted',
    ])
  })
  const dateStr = rcpFilters.from_date && rcpFilters.to_date
    ? `${rcpFilters.from_date}_to_${rcpFilters.to_date}`
    : new Date().toISOString().split('T')[0]
  downloadCSV(rows, `Receipt_Register_${dateStr}.csv`)
}

const downloadCSV = (rows, filename) => {
  const csvContent = rows
    .map((r) =>
      r
        .map((cell) => {
          const str = cell === null || cell === undefined ? '' : String(cell)
          if (str.includes(',') || str.includes('"') || str.includes('\n')) {
            return `"${str.replace(/"/g, '""')}"`
          }
          return str
        })
        .join(',')
    )
    .join('\r\n')

  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.setAttribute('href', url)
  link.setAttribute('download', filename)
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
  showToast(`📥 Exported ${filename}`)
}

// Right-side Menu Items
const menuItems = [
  { isHeader: true, label: '📋 REGISTERS' },
  { key: 'O', label: 'Sales Outstanding Register', action: () => switchType('SalesOutstanding') },
  { key: 'I', label: 'Item-Wise Register', action: () => switchType('ItemWise') },
  { key: 'P', label: 'Purchase Register', action: () => switchType('Purchase') },
  { key: 'S', label: 'Sales Register', action: () => switchType('Sell') },
  { key: 'M', label: 'Payment Register', action: () => switchType('Payment') },
  { key: 'R', label: 'Receipt Register', action: () => switchType('Receipt') },

  { isHeader: true, label: '⚡ NEW VOUCHERS' },
  { key: 'F9', label: 'New Purchase Entry', action: () => router.push('/purchase') },
  { key: 'F8', label: 'New Sales Entry', action: () => router.push('/sell') },
  { key: 'F7', label: 'New Payment Entry', action: () => router.push('/payment') },
  { key: 'F6', label: 'New Receipt Entry', action: () => router.push('/receipt') },

  { isHeader: true, label: '🏢 MASTERS' },
  { key: 'B', label: 'Brokers Directory', action: () => router.push('/brokers') },
  { key: 'K', label: 'Rate Configurations', action: () => router.push('/rate-configs') },
  { key: 'Esc', label: 'Gateway of Brokerage', action: () => router.push('/') },
]

const handleSelect = (idx) => {
  if (menuItems[idx].isHeader) return
  menuItems[idx].action()
}

const handleTypeFromQuery = (qType) => {
  if (qType === 'SalesOutstanding' || qType === 'Outstanding' || qType === 'outstanding') {
    currentType.value = 'SalesOutstanding'
    loadSalesOutstanding()
  } else if (qType === 'ItemWise' || qType === 'item-wise' || qType === 'items') {
    currentType.value = 'ItemWise'
    loadItemWiseData()
  } else if (qType === 'Payment' || qType === 'payment') {
    currentType.value = 'Payment'
    loadPaymentData()
  } else if (qType === 'Receipt' || qType === 'receipt') {
    currentType.value = 'Receipt'
    loadReceiptData()
  } else if (qType === 'Sales' || qType === 'Sell') {
    currentType.value = 'Sell'
    loadData()
  } else {
    currentType.value = 'Purchase'
    loadData()
  }
}

watch(
  () => route.query.type,
  (newType) => {
    handleTypeFromQuery(newType)
  }
)

onMounted(() => {
  handleTypeFromQuery(route.query.type)
})
</script>

<style scoped>
/* Responsive Layout & Table Containers */
.register-table-wrapper {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 6px;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  margin-bottom: 20px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}

.register-data-table {
  width: 100%;
  min-width: 1100px;
  border-collapse: collapse;
  font-size: 12.5px;
}

.register-data-table th {
  position: sticky;
  top: 0;
  z-index: 2;
  background: var(--navy);
  color: #ffffff;
  padding: 10px 12px;
  font-weight: 700;
  font-size: 11.5px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  border-right: 1px solid rgba(255, 255, 255, 0.12);
  white-space: nowrap;
}

.register-data-table th:last-child {
  border-right: none;
}

.register-data-table td {
  padding: 9px 12px;
  border-bottom: 1px solid var(--line);
  border-right: 1px solid var(--line);
  color: var(--text);
  vertical-align: middle;
}

.register-data-table td:last-child {
  border-right: none;
}

.register-data-table tr:hover {
  background: var(--table-hover);
}

/* Specific Column Sizing & Formatting */
.col-id {
  min-width: 125px;
  font-family: var(--font-mono);
  font-weight: 600;
  font-size: 12px;
}

.entry-link {
  color: var(--blue);
  text-decoration: none;
  font-weight: 600;
}

.entry-link:hover {
  text-decoration: underline;
}

.col-date {
  min-width: 95px;
  white-space: nowrap;
  font-size: 12px;
}

.col-broker {
  min-width: 160px;
  max-width: 230px;
  white-space: normal;
  line-height: 1.35;
}

.broker-name-cell {
  font-weight: 700;
  color: var(--navy);
}

.broker-id-sub {
  font-size: 10.5px;
  color: var(--muted);
  font-family: var(--font-mono);
}

/* Commodity & Group Column - Key Deliverable */
.col-commodity {
  min-width: 270px;
  max-width: 380px;
  white-space: normal !important;
}

.commodity-cell {
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding: 2px 0;
}

.commodity-items-wrap {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.commodity-item-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 2px 0;
  border-bottom: 1px dashed rgba(0, 0, 0, 0.06);
}

.commodity-item-row:last-child {
  border-bottom: none;
}

.commodity-item-title {
  font-weight: 600;
  color: var(--navy);
  font-size: 12.5px;
  word-break: break-word;
}

.group-pill {
  font-size: 10px;
  font-weight: 700;
  padding: 2px 6px;
  border-radius: 4px;
  white-space: nowrap;
  flex-shrink: 0;
  letter-spacing: 0.3px;
}

.selected-groups-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px;
  margin-top: 3px;
  padding-top: 3px;
  border-top: 1px solid rgba(0, 0, 0, 0.05);
}

.selected-groups-caption {
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  color: var(--muted);
  letter-spacing: 0.5px;
  margin-right: 2px;
}

.col-num {
  min-width: 120px;
  text-align: right;
  font-variant-numeric: tabular-nums;
  font-weight: 600;
}

.subtotal-cell {
  color: var(--navy);
}

.col-gst {
  min-width: 125px;
  text-align: right;
  font-size: 11.5px;
  color: #166534;
}

.col-grand {
  min-width: 130px;
  text-align: right;
  font-weight: 800;
  color: var(--blue);
}

.col-method {
  min-width: 95px;
  text-align: center;
}

.col-rate {
  min-width: 110px;
  text-align: right;
  font-family: var(--font-mono);
}

.col-brk {
  min-width: 115px;
  text-align: right;
  font-weight: 800;
  color: var(--green);
}

.col-status {
  min-width: 80px;
  text-align: center;
}

.empty-cell {
  text-align: center;
  padding: 36px;
  color: var(--muted);
}

.muted-note {
  font-size: 11px;
  color: var(--muted);
}

/* Mobile Scroll Cue */
.mobile-scroll-cue {
  display: none;
  background: var(--blue-soft, #eff6ff);
  color: var(--blue, #2563eb);
  font-size: 11.5px;
  font-weight: 600;
  padding: 6px 12px;
  border-radius: 4px;
  margin-bottom: 8px;
  border: 1px solid rgba(37, 99, 235, 0.15);
  align-items: center;
  gap: 6px;
}

.cue-icon {
  font-size: 14px;
  animation: nudgeHorizontal 1.5s infinite ease-in-out;
}

@keyframes nudgeHorizontal {
  0%, 100% { transform: translateX(0); }
  50% { transform: translateX(4px); }
}

/* Responsive Metric Summary Ribbon */
.register-metric-ribbon {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
  margin-bottom: 18px;
}

.register-metric-card {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 12px 14px;
  min-width: 0;
  transition: transform 0.12s ease, box-shadow 0.12s ease;
}

.register-metric-card:hover {
  transform: translateY(-1px);
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.04);
}

.metric-card-label {
  font-size: 10.5px;
  color: var(--muted);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.metric-card-val {
  font-size: clamp(16px, 1.6vw, 22px);
  font-weight: 800;
  margin-top: 3px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.navy-val { color: var(--navy); }
.green-text { color: #166534; }
.blue-text { color: var(--blue); }
.brk-text { color: var(--green); }

.metric-card-gst {
  background: #f0fdf4;
  border-color: #bbf7d0;
}

.metric-card-grand {
  background: #eff6ff;
  border-color: #bfdbfe;
}

.metric-card-brokerage {
  background: var(--green-soft);
  border-color: rgba(27, 135, 63, 0.2);
}

/* Responsive Filter Bar */
.register-filter-bar {
  background: var(--panel-soft);
  padding: 12px 16px;
  border-radius: 6px;
  border: 1px solid var(--line);
  margin-bottom: 16px;
  display: flex;
  gap: 14px;
  align-items: flex-end;
  flex-wrap: wrap;
}

.filter-date {
  min-width: 140px;
  flex: 1 1 140px;
}

.filter-broker {
  min-width: 220px;
  flex: 2 1 220px;
}

.filter-actions {
  display: flex;
  align-items: flex-end;
}

.sync-period-toggle {
  font-size: 11px;
  font-weight: 600;
  color: var(--muted);
  display: inline-flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  padding: 4px 8px;
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 4px;
  transition: all 0.15s ease;
  user-select: none;
}

.sync-period-toggle:hover {
  color: var(--text);
  border-color: var(--line-dark);
}

/* Register Sub-Nav & Mode Switcher */
.register-subnav-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 12px;
  padding-bottom: 10px;
  border-bottom: 1.5px solid var(--line);
}

.view-mode-pills {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.register-top-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

/* Broker Grouping Header & Rows */
.broker-group-header-row td {
  background: #f8fafc;
  border-top: 2px solid var(--navy) !important;
  border-bottom: 1px solid #cbd5e1 !important;
  padding: 9px 14px !important;
}

.broker-group-header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  color: var(--navy);
}

.broker-header-badges {
  display: flex;
  gap: 6px;
  align-items: center;
}

.ref-badge {
  background: #f1f5f9;
  color: #334155;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 600;
  border: 1px solid #e2e8f0;
  display: inline-block;
}

.party-name-cell {
  font-weight: 700;
  color: var(--navy);
  font-size: 12.5px;
  line-height: 1.35;
}

.item-name-cell {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.item-name-title {
  font-weight: 600;
  color: var(--navy);
}

/* Subtotal Totals Row per Broker Group */
.broker-group-totals-row td {
  background: #f1f5f9;
  border-top: 1.5px solid #cbd5e1 !important;
  border-bottom: 2px solid #94a3b8 !important;
  padding: 8px 12px !important;
}

.totals-title-cell {
  text-align: right;
  font-weight: 700;
  color: var(--navy);
  text-transform: uppercase;
  font-size: 11px;
  letter-spacing: 0.5px;
}

.totals-cell {
  color: var(--navy);
}

.totals-val {
  font-size: 12.5px;
}

/* Overall Register Grand Totals */
.register-overall-totals-row td {
  background: #0f172a !important;
  color: #ffffff !important;
  border-top: 2px solid #000000 !important;
  padding: 11px 12px !important;
  font-weight: 800;
}

.overall-totals-title {
  text-align: right;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.8px;
  color: #e2e8f0;
}

.overall-totals-val {
  font-size: 13.5px;
  font-family: var(--font-mono);
}

/* Utility Helpers */
.text-right { text-align: right !important; }
.text-center { text-align: center !important; }
.text-muted { color: var(--muted); }
.font-semibold { font-weight: 600; }
.font-bold { font-weight: 700; }
.font-extrabold { font-weight: 800; }
.font-mono { font-family: var(--font-mono); }

/* Media Queries for Mobile & Tablet Responsiveness */
@media (max-width: 1024px) {
  .mobile-scroll-cue {
    display: flex;
  }
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }

  .register-tabs-group {
    display: grid !important;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
  }

  .register-tabs-group .btn {
    width: 100%;
    justify-content: center;
    font-size: 11.5px;
    padding: 7px 8px;
  }

  .register-filter-bar {
    flex-direction: column;
    align-items: stretch;
    gap: 10px;
    padding: 12px;
  }

  .filter-date,
  .filter-broker,
  .filter-actions {
    width: 100% !important;
    min-width: 0 !important;
    flex: none !important;
  }

  .filter-actions .btn {
    width: 100%;
  }

  .register-metric-ribbon {
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
  }

  .register-metric-card {
    padding: 10px 12px;
  }

  .metric-card-val {
    font-size: 16px;
  }
}

@media (max-width: 480px) {
  .register-tabs-group {
    grid-template-columns: 1fr;
  }

  .register-metric-ribbon {
    grid-template-columns: 1fr;
  }
}

/* Register Currency Toggle */
.register-currency-toggle {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.curr-toggle-label {
  font-size: 11.5px;
  font-weight: 700;
  color: var(--muted);
}

.curr-pill-box {
  display: inline-flex;
  background: var(--panel-soft);
  border: 1px solid var(--line);
  border-radius: 6px;
  padding: 2px;
  gap: 2px;
}

.curr-select-btn {
  font-size: 11px !important;
  font-weight: 700 !important;
  padding: 3px 8px !important;
  border-radius: 4px !important;
  border: none !important;
  transition: all 0.15s ease;
}

.metric-sub-val {
  font-size: 11px;
  color: var(--muted);
  font-weight: 600;
  margin-top: 2px;
  font-family: var(--font-mono);
}

.btn-voucher-link {
  background: none;
  border: none;
  padding: 0;
  font-family: var(--font-mono);
  font-weight: 700;
  color: var(--blue);
  cursor: pointer;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 12px;
  transition: color 0.15s ease;
}

.btn-voucher-link:hover {
  text-decoration: underline;
  color: var(--navy);
}

.btn-voucher-link.green-link {
  color: var(--green);
}

.btn-voucher-link.green-link:hover {
  color: #14532d;
}
</style>
