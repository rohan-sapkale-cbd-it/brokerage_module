<template>
  <div v-if="isOpen" class="modal-overlay voucher-modal-overlay" @click.self="closeModal">
    <div class="modal-dialog voucher-modal-dialog" style="max-width: 1040px; width: 95%; max-height: 92vh;">
      <!-- Modal Header -->
      <div class="modal-header" style="background: var(--navy-deep); color: #fff; padding: 14px 20px; display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid var(--blue);">
        <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
          <span style="font-size: 22px;">{{ voucherIcon }}</span>
          <div>
            <div style="display: flex; align-items: center; gap: 8px;">
              <h2 style="font-size: 17px; font-weight: 800; margin: 0; color: #fff; letter-spacing: 0.3px;">
                {{ voucherDisplayTitle }}
              </h2>
              <span class="badge" :class="voucherTypeBadgeClass" style="font-size: 11px;">
                {{ voucherTypeBadgeLabel }}
              </span>
              <span
                v-if="voucherData?.settlement_status"
                class="badge"
                :class="voucherData.settlement_status === 'Settled' ? 'badge-green' : (voucherData.settlement_status === 'Partially Settled' ? 'badge-amber' : 'badge-purple')"
                style="font-size: 11px;"
              >
                {{ voucherData.settlement_status }}
              </span>
            </div>
            <div style="font-size: 12px; color: #cbd5e1; margin-top: 3px; display: flex; align-items: center; gap: 10px;">
              <span>Voucher No: <strong style="color: #fff; font-family: var(--font-mono);">{{ currentVoucherNo }}</strong></span>
              <button
                type="button"
                class="btn-copy-mini"
                @click="copyVoucherId"
                :title="copied ? 'Copied!' : 'Copy Voucher ID'"
              >
                {{ copied ? '✓ Copied' : '📋 Copy' }}
              </button>
              <span>Date: <strong style="color: #fff;">{{ voucherData?.posting_date || '—' }}</strong></span>
            </div>
          </div>
        </div>

        <div style="display: flex; align-items: center; gap: 8px;" class="no-print">
          <button
            type="button"
            class="btn btn-sm btn-secondary"
            style="background: rgba(255, 255, 255, 0.12); color: #fff; border: 1px solid rgba(255, 255, 255, 0.25); font-weight: 700; display: inline-flex; align-items: center; gap: 5px;"
            @click="printVoucher"
            title="Print Voucher Receipt"
          >
            <span>🖨️ Print</span>
          </button>
          <a
            v-if="deskUrl"
            :href="deskUrl"
            target="_blank"
            class="btn btn-sm btn-secondary"
            style="background: rgba(255, 255, 255, 0.12); color: #fff; border: 1px solid rgba(255, 255, 255, 0.25); font-weight: 700; text-decoration: none; display: inline-flex; align-items: center; gap: 4px;"
            title="Open in Frappe Desk"
          >
            <span>↗ Desk</span>
          </a>
          <button
            type="button"
            class="btn btn-sm btn-secondary"
            style="background: rgba(255, 255, 255, 0.18); color: #fff; border: none; font-weight: 800; font-size: 14px; padding: 4px 10px;"
            @click="closeModal"
            title="Close (Esc)"
          >
            ✕
          </button>
        </div>
      </div>

      <!-- Modal Body -->
      <div class="modal-body voucher-print-area" style="overflow-y: auto; padding: 20px; background: var(--bg);">
        <!-- Loading State -->
        <div v-if="loading" style="padding: 60px 20px; text-align: center; color: var(--muted);">
          <div style="font-size: 32px; animation: spin 1s linear infinite; display: inline-block; margin-bottom: 12px;">⏳</div>
          <div style="font-weight: 700; font-size: 15px; color: var(--text);">Loading voucher details...</div>
          <div style="font-size: 12px; color: var(--muted); margin-top: 4px;">Fetching records for {{ currentVoucherNo }}</div>
        </div>

        <!-- Error State -->
        <div v-else-if="error" style="padding: 40px 20px; text-align: center; background: var(--panel); border: 1px solid var(--red); border-radius: 8px;">
          <div style="font-size: 36px; margin-bottom: 10px;">⚠️</div>
          <div style="font-weight: 800; font-size: 16px; color: var(--red);">Unable to Load Voucher</div>
          <div style="font-size: 13px; color: var(--muted); margin-top: 6px;">{{ error }}</div>
          <button type="button" class="btn btn-secondary btn-sm" style="margin-top: 14px;" @click="fetchVoucher">
            🔄 Retry
          </button>
        </div>

        <!-- Voucher Content -->
        <div v-else-if="voucherData" class="voucher-content">
          <!-- Print-Only Header Banner -->
          <div class="print-only-header">
            <div style="text-align: center; margin-bottom: 12px; border-bottom: 2px solid #000; padding-bottom: 8px;">
              <h1 style="font-size: 20px; margin: 0; font-weight: 900; text-transform: uppercase;">
                {{ voucherData.company || 'Brokerage Trading Desk' }}
              </h1>
              <div style="font-size: 13px; font-weight: 700; margin-top: 2px;">
                {{ voucherDisplayTitle.toUpperCase() }}
              </div>
              <div style="font-size: 11px; margin-top: 2px;">
                Voucher No: <strong>{{ currentVoucherNo }}</strong> | Date: <strong>{{ voucherData.posting_date }}</strong>
              </div>
            </div>
          </div>

          <!-- Top Meta Cards -->
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 18px;">
            <!-- Broker Info -->
            <div class="info-card">
              <div class="info-label">🤝 Broker</div>
              <div class="info-value-main">{{ voucherData.broker_name || voucherData.broker || '—' }}</div>
              <div class="info-sub" v-if="voucherData.broker && voucherData.broker !== voucherData.broker_name">
                ID: {{ voucherData.broker }}
              </div>
            </div>

            <!-- Party / Counterparty -->
            <div class="info-card" v-if="voucherData.party_name">
              <div class="info-label">
                {{ isSalesVoucher ? '👤 Customer / Buyer' : (isPurchaseVoucher ? '🏭 Supplier / Seller' : '👤 Party') }}
              </div>
              <div class="info-value-main">{{ voucherData.party_name }}</div>
              <div class="info-sub" v-if="voucherData.ref_no">Ref No: {{ voucherData.ref_no }}</div>
            </div>

            <!-- Linked Voucher if Payment / Receipt -->
            <div class="info-card" v-if="isSettlementEntry && voucherData.target_voucher_no" style="border-left: 4px solid var(--blue);">
              <div class="info-label">
                🔗 Linked {{ voucherData.target_voucher_type === 'Broker Sales Entry' ? 'Sell Voucher' : 'Purchase Voucher' }}
              </div>
              <div style="display: flex; align-items: center; justify-content: space-between; margin-top: 4px;">
                <span style="font-family: var(--font-mono); font-weight: 800; color: var(--blue); font-size: 14px;">
                  {{ voucherData.target_voucher_no }}
                </span>
                <button
                  type="button"
                  class="btn btn-sm btn-primary no-print"
                  style="font-size: 11px; padding: 2px 8px; font-weight: 700;"
                  @click="switchVoucher(voucherData.target_voucher_no, voucherData.target_voucher_type)"
                >
                  View ↗
                </button>
              </div>
              <div class="info-sub">Click to view trade voucher</div>
            </div>

            <!-- Payment Mode / Ref for Payment/Receipt -->
            <div class="info-card" v-if="isSettlementEntry">
              <div class="info-label">💳 Mode &amp; Reference</div>
              <div class="info-value-main">{{ voucherData.payment_mode || 'Bank Transfer' }}</div>
              <div class="info-sub" v-if="voucherData.reference_no">
                Ref: {{ voucherData.reference_no }} {{ voucherData.reference_date ? '(' + voucherData.reference_date + ')' : '' }}
              </div>
            </div>

            <!-- Date & Status -->
            <div class="info-card">
              <div class="info-label">📅 Date &amp; Company</div>
              <div class="info-value-main">{{ voucherData.posting_date }}</div>
              <div class="info-sub">{{ voucherData.company || 'Frappe Desk' }}</div>
            </div>
          </div>

          <!-- ========================================== -->
          <!-- CASE 1: TRADE VOUCHER (PURCHASE / SALES)   -->
          <!-- ========================================== -->
          <template v-if="!isSettlementEntry">
            <!-- 3 Core Financial KPI Cards -->
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 20px;">
              <div class="kpi-card" style="border-left: 4px solid var(--navy);">
                <div class="kpi-title">Net Taxable Amount</div>
                <div class="kpi-value">{{ formatMoney(voucherData.trade_amount) }}</div>
                <div class="kpi-sub">Commodity base value</div>
              </div>

              <div class="kpi-card" style="border-left: 4px solid var(--teal);">
                <div class="kpi-title">Total GST Amount</div>
                <div class="kpi-value" style="color: var(--teal);">{{ formatMoney(voucherData.total_gst_amount) }}</div>
                <div class="kpi-sub">CGST + SGST applied</div>
              </div>

              <div class="kpi-card" style="border-left: 4px solid var(--blue);">
                <div class="kpi-title">Grand Total (Invoice Total)</div>
                <div class="kpi-value" style="color: var(--blue);">{{ formatMoney(voucherData.grand_total) }}</div>
                <div class="kpi-sub">Net Trade + Taxes</div>
              </div>

              <div class="kpi-card" style="border-left: 4px solid var(--green);">
                <div class="kpi-title">Settled / Paid Amount</div>
                <div class="kpi-value" style="color: var(--green);">{{ formatMoney(voucherData.settled_amount) }}</div>
                <div class="kpi-sub">{{ voucherData.settlement_status || 'Pending' }}</div>
              </div>

              <div class="kpi-card" style="border-left: 4px solid var(--amber);">
                <div class="kpi-title">Outstanding Due Balance</div>
                <div class="kpi-value" :style="{ color: voucherData.outstanding_amount > 0 ? 'var(--amber)' : 'var(--green)' }">
                  {{ formatMoney(voucherData.outstanding_amount) }}
                </div>
                <div class="kpi-sub">{{ voucherData.outstanding_amount > 0 ? 'Pending collection/payment' : '✅ 100% Fully settled' }}</div>
              </div>

              <div class="kpi-card" style="border-left: 4px solid #8b5cf6;">
                <div class="kpi-title">Total Brokerage</div>
                <div class="kpi-value" style="color: #8b5cf6;">{{ formatMoney(voucherData.brokerage_amount) }}</div>
                <div class="kpi-sub">Commission to broker</div>
              </div>
            </div>

            <!-- Items Table Section -->
            <div class="section-card" style="margin-bottom: 20px;">
              <div class="section-card-header">
                <span style="font-size: 14px; font-weight: 800; color: var(--navy); display: flex; align-items: center; gap: 6px;">
                  <span>📦 Commodity Line Items</span>
                  <span class="badge badge-blue" style="font-size: 11px;">
                    {{ voucherData.items?.length || 0 }} Items
                  </span>
                </span>
              </div>
              <div class="table-responsive" style="overflow-x: auto;">
                <table class="data-table" style="width: 100%; font-size: 12px; margin: 0;">
                  <thead>
                    <tr style="background: var(--panel-soft);">
                      <th style="width: 36px; text-align: center;">#</th>
                      <th style="min-width: 160px;">Item / Commodity</th>
                      <th style="min-width: 100px;">Group / HSN</th>
                      <th style="text-align: right; min-width: 90px;">Quantity (Qtl)</th>
                      <th style="text-align: right; min-width: 70px;">Bags</th>
                      <th style="text-align: right; min-width: 90px;">Rate (₹)</th>
                      <th style="text-align: right; min-width: 110px;">Taxable Amt (₹)</th>
                      <th style="text-align: right; min-width: 100px;">GST (₹)</th>
                      <th style="text-align: right; min-width: 110px;">Grand Total (₹)</th>
                      <th style="text-align: center; min-width: 100px;">Brokerage</th>
                      <th style="text-align: right; min-width: 90px;">Brk Amt (₹)</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="(itm, idx) in (voucherData.items || [])" :key="idx">
                      <td style="text-align: center; color: var(--muted); font-weight: 600;">{{ idx + 1 }}</td>
                      <td>
                        <div style="font-weight: 700; color: var(--navy);">{{ itm.item_name || itm.item }}</div>
                        <div style="font-size: 11px; color: var(--muted);" v-if="itm.item && itm.item !== itm.item_name">
                          Code: {{ itm.item }}
                        </div>
                      </td>
                      <td>
                        <span v-if="itm.stock_group" class="badge badge-purple" style="font-size: 10px;">
                          {{ itm.stock_group }}
                        </span>
                        <span v-if="itm.hsn_code" style="display: block; font-size: 10.5px; color: var(--muted); margin-top: 2px;">
                          HSN: {{ itm.hsn_code }}
                        </span>
                      </td>
                      <td style="text-align: right; font-weight: 700;">{{ formatNumber(itm.quantity) }}</td>
                      <td style="text-align: right;">{{ itm.bags ? formatNumber(itm.bags) : '—' }}</td>
                      <td style="text-align: right; font-weight: 600;">{{ formatMoney(itm.rate) }}</td>
                      <td style="text-align: right; font-weight: 700; color: var(--navy);">
                        {{ formatMoney(itm.trade_amount) }}
                      </td>
                      <td style="text-align: right; color: var(--teal); font-weight: 600;">
                        <div>{{ formatMoney(itm.total_gst_amount) }}</div>
                        <div style="font-size: 10px; color: var(--muted);">@ {{ itm.gst_rate }}%</div>
                      </td>
                      <td style="text-align: right; font-weight: 800; color: var(--blue);">
                        {{ formatMoney(itm.grand_total || (itm.trade_amount + (itm.total_gst_amount || 0))) }}
                      </td>
                      <td style="text-align: center;">
                        <span class="badge" :class="itm.brokerage_method === 'Percentage' ? 'badge-blue' : 'badge-amber'" style="font-size: 10px;">
                          {{ itm.brokerage_rate }} {{ itm.brokerage_method === 'Percentage' ? '%' : '/Qtl' }}
                        </span>
                      </td>
                      <td style="text-align: right; font-weight: 700; color: #8b5cf6;">
                        {{ formatMoney(itm.brokerage_amount) }}
                      </td>
                    </tr>
                  </tbody>
                  <tfoot>
                    <tr style="background: var(--panel-soft); font-weight: 800; border-top: 2px solid var(--line);">
                      <td colspan="3" style="text-align: right; text-transform: uppercase; font-size: 11px;">Totals:</td>
                      <td style="text-align: right;">{{ formatNumber(totalQuantity) }}</td>
                      <td style="text-align: right;">{{ formatNumber(totalBags) }}</td>
                      <td></td>
                      <td style="text-align: right; color: var(--navy);">{{ formatMoney(voucherData.trade_amount) }}</td>
                      <td style="text-align: right; color: var(--teal);">{{ formatMoney(voucherData.total_gst_amount) }}</td>
                      <td style="text-align: right; color: var(--blue);">{{ formatMoney(voucherData.grand_total) }}</td>
                      <td></td>
                      <td style="text-align: right; color: #8b5cf6;">{{ formatMoney(voucherData.brokerage_amount) }}</td>
                    </tr>
                  </tfoot>
                </table>
              </div>
            </div>

            <!-- Settlement History / Ledger Entries -->
            <div class="section-card">
              <div class="section-card-header" style="display: flex; justify-content: space-between; align-items: center;">
                <span style="font-size: 14px; font-weight: 800; color: var(--navy); display: flex; align-items: center; gap: 6px;">
                  <span>📜 Payment &amp; Settlement History</span>
                  <span class="badge badge-green" style="font-size: 11px;">
                    {{ voucherData.settlement_entries?.length || 0 }} Installments
                  </span>
                </span>
                <span style="font-size: 12px; color: var(--muted);">
                  Settlement Status: <strong style="color: var(--text);">{{ voucherData.settlement_status || 'Pending' }}</strong>
                </span>
              </div>

              <div v-if="voucherData.settlement_entries && voucherData.settlement_entries.length > 0" class="table-responsive" style="overflow-x: auto;">
                <table class="data-table" style="width: 100%; font-size: 12px; margin: 0;">
                  <thead>
                    <tr style="background: var(--panel-soft);">
                      <th style="width: 36px; text-align: center;">#</th>
                      <th>Date</th>
                      <th>Entry ID</th>
                      <th>Type</th>
                      <th>Mode &amp; Reference</th>
                      <th style="text-align: right;">Amount Paid (₹)</th>
                      <th style="text-align: right;">Total Paid After</th>
                      <th style="text-align: right;">Remaining Due</th>
                      <th style="text-align: center;">Status</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="(entry, eIdx) in voucherData.settlement_entries" :key="entry.entry_id">
                      <td style="text-align: center; color: var(--muted); font-weight: 600;">{{ eIdx + 1 }}</td>
                      <td style="font-weight: 600; white-space: nowrap;">{{ entry.posting_date }}</td>
                      <td>
                        <button
                          type="button"
                          class="btn-link-action"
                          @click="switchVoucher(entry.entry_id, entry.entry_type === 'Payment' ? 'Broker Payment Entry' : 'Broker Receipt Entry')"
                          title="Click to view this payment voucher"
                        >
                          {{ entry.entry_id }} ↗
                        </button>
                      </td>
                      <td>
                        <span class="badge" :class="entry.entry_type === 'Payment' ? 'badge-blue' : 'badge-green'" style="font-size: 10px;">
                          {{ entry.entry_type === 'Payment' ? '💳 Payment' : '🧾 Receipt' }}
                        </span>
                      </td>
                      <td>
                        <span style="font-weight: 600;">{{ entry.payment_mode || 'Bank Transfer' }}</span>
                        <span v-if="entry.reference_no" style="display: block; font-size: 11px; color: var(--muted);">
                          Ref: {{ entry.reference_no }}
                        </span>
                      </td>
                      <td style="text-align: right; font-weight: 800; color: var(--green);">
                        {{ formatMoney(entry.amount) }}
                      </td>
                      <td style="text-align: right; font-weight: 600;">
                        {{ formatMoney(entry.running_paid || entry.total_paid_after) }}
                      </td>
                      <td style="text-align: right; font-weight: 700;" :style="{ color: entry.running_balance > 0 ? 'var(--amber)' : 'var(--green)' }">
                        {{ formatMoney(entry.running_balance !== undefined ? entry.running_balance : entry.balance_amount) }}
                      </td>
                      <td style="text-align: center;">
                        <span class="badge" :class="entry.status === 'Submitted' ? 'badge-green' : 'badge-amber'" style="font-size: 10px;">
                          {{ entry.status }}
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <div v-else style="padding: 24px; text-align: center; color: var(--muted); background: var(--panel-soft); border-radius: 6px;">
                <div style="font-size: 24px; margin-bottom: 6px;">📭</div>
                <div style="font-weight: 600; font-size: 13px;">No settlement or payment entries recorded yet.</div>
                <div style="font-size: 11.5px; margin-top: 2px;">Voucher remains full outstanding: {{ formatMoney(voucherData.outstanding_amount || voucherData.grand_total) }}</div>
              </div>
            </div>
          </template>

          <!-- ============================================== -->
          <!-- CASE 2: SETTLEMENT VOUCHER (PAYMENT / RECEIPT) -->
          <!-- ============================================== -->
          <template v-else>
            <!-- Settlement KPI Cards -->
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; margin-bottom: 20px;">
              <div class="kpi-card" style="border-left: 4px solid var(--blue);">
                <div class="kpi-title">Voucher Total Amount</div>
                <div class="kpi-value" style="color: var(--blue);">{{ formatMoney(voucherData.voucher_total_amount) }}</div>
                <div class="kpi-sub">Original trade voucher grand total</div>
              </div>

              <div class="kpi-card" style="border-left: 4px solid var(--muted);">
                <div class="kpi-title">Previously Paid</div>
                <div class="kpi-value" style="color: var(--muted);">{{ formatMoney(voucherData.previously_paid_amount) }}</div>
                <div class="kpi-sub">Prior installments sum</div>
              </div>

              <div class="kpi-card" style="border-left: 4px solid var(--green);">
                <div class="kpi-title">
                  {{ voucherData.voucher_type === 'Broker Payment Entry' ? 'Amount Paid in this Entry' : 'Amount Received in this Entry' }}
                </div>
                <div class="kpi-value" style="color: var(--green);">{{ formatMoney(voucherData.amount) }}</div>
                <div class="kpi-sub">{{ voucherData.payment_mode || 'Bank Transfer' }}</div>
              </div>

              <div class="kpi-card" style="border-left: 4px solid var(--amber);">
                <div class="kpi-title">Remaining Balance After</div>
                <div class="kpi-value" :style="{ color: voucherData.balance_amount > 0 ? 'var(--amber)' : 'var(--green)' }">
                  {{ formatMoney(voucherData.balance_amount) }}
                </div>
                <div class="kpi-sub">{{ voucherData.balance_amount > 0 ? 'Balance still due' : '✅ 100% Fully settled' }}</div>
              </div>
            </div>

            <!-- Settlement Details Section -->
            <div class="section-card" style="margin-bottom: 20px;">
              <div class="section-card-header">
                <span style="font-size: 14px; font-weight: 800; color: var(--navy);">
                  📋 Transaction &amp; Settlement Specifications
                </span>
              </div>
              <div style="padding: 16px; display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px;">
                <div>
                  <div style="font-size: 11.5px; color: var(--muted); font-weight: 700; text-transform: uppercase;">Payment Mode</div>
                  <div style="font-size: 14px; font-weight: 800; color: var(--navy); margin-top: 2px;">
                    {{ voucherData.payment_mode || 'Bank Transfer' }}
                  </div>
                </div>

                <div>
                  <div style="font-size: 11.5px; color: var(--muted); font-weight: 700; text-transform: uppercase;">Transaction Reference No</div>
                  <div style="font-size: 14px; font-weight: 700; color: var(--text); margin-top: 2px; font-family: var(--font-mono);">
                    {{ voucherData.reference_no || '—' }}
                  </div>
                </div>

                <div>
                  <div style="font-size: 11.5px; color: var(--muted); font-weight: 700; text-transform: uppercase;">Reference Date</div>
                  <div style="font-size: 14px; font-weight: 700; color: var(--text); margin-top: 2px;">
                    {{ voucherData.reference_date || '—' }}
                  </div>
                </div>

                <div>
                  <div style="font-size: 11.5px; color: var(--muted); font-weight: 700; text-transform: uppercase;">Target Voucher Type</div>
                  <div style="font-size: 14px; font-weight: 700; color: var(--navy); margin-top: 2px;">
                    {{ voucherData.target_voucher_type || '—' }}
                  </div>
                </div>

                <div v-if="voucherData.remarks" style="grid-column: 1 / -1;">
                  <div style="font-size: 11.5px; color: var(--muted); font-weight: 700; text-transform: uppercase;">Remarks &amp; Notes</div>
                  <div style="font-size: 13px; color: var(--text); margin-top: 4px; background: var(--panel-soft); padding: 8px 12px; border-radius: 6px; border: 1px solid var(--line);">
                    {{ voucherData.remarks }}
                  </div>
                </div>
              </div>
            </div>

            <!-- Linked Trade Voucher Action Banner -->
            <div v-if="voucherData.target_voucher_no" class="section-card" style="padding: 16px; background: linear-gradient(135deg, rgba(47, 111, 214, 0.05) 0%, rgba(19, 43, 78, 0.08) 100%); border: 1px solid var(--line); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
              <div>
                <div style="font-size: 14px; font-weight: 800; color: var(--navy);">
                  View Complete Trade Voucher ({{ voucherData.target_voucher_no }})
                </div>
                <div style="font-size: 12px; color: var(--muted); margin-top: 2px;">
                  Open line items, GST breakdown, and all settlement installments for this linked voucher.
                </div>
              </div>
              <button
                type="button"
                class="btn btn-primary"
                style="font-weight: 700; display: inline-flex; align-items: center; gap: 6px;"
                @click="switchVoucher(voucherData.target_voucher_no, voucherData.target_voucher_type)"
              >
                <span>🔍 Open {{ voucherData.target_voucher_type === 'Broker Sales Entry' ? 'Sell Voucher' : 'Purchase Voucher' }}</span>
              </button>
            </div>
          </template>

          <!-- Audit Footer -->
          <div style="margin-top: 20px; padding-top: 12px; border-top: 1px solid var(--line); font-size: 11px; color: var(--muted); display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px;">
            <div>
              <span>Created by: <strong>{{ voucherData.owner || 'System' }}</strong></span>
              <span v-if="voucherData.creation" style="margin-left: 10px;">At: {{ voucherData.creation }}</span>
            </div>
            <div>
              <span v-if="voucherData.modified">Last Modified: {{ voucherData.modified }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Modal Footer -->
      <div class="modal-footer" style="padding: 12px 20px; background: var(--panel); border-top: 1px solid var(--line); display: flex; justify-content: space-between; align-items: center;">
        <div style="font-size: 12px; color: var(--muted);">
          <span v-if="voucherHistory.length > 0">
            <button
              type="button"
              class="btn btn-sm btn-secondary"
              style="font-size: 11px; padding: 2px 8px;"
              @click="goBackHistory"
            >
              ← Back to previous voucher
            </button>
          </span>
        </div>

        <div style="display: flex; gap: 8px;">
          <button
            type="button"
            class="btn btn-secondary btn-sm"
            style="font-weight: 700;"
            @click="closeModal"
          >
            Close (<kbd style="font-size: 10px;">Esc</kbd>)
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useFrappeApi } from '../composables/useFrappeApi'
import { useDollarRate } from '../composables/useDollarRate'

const props = defineProps({
  isOpen: { type: Boolean, default: false },
  voucherNo: { type: String, default: '' },
  voucherType: { type: String, default: '' },
})

const emit = defineEmits(['close'])

const { getFullVoucher } = useFrappeApi()
const { currencyMode, toUsd, formatUsd } = useDollarRate()

const currentVoucherNo = ref('')
const currentVoucherType = ref('')
const voucherData = ref(null)
const loading = ref(false)
const error = ref(null)
const copied = ref(false)
const voucherHistory = ref([])

watch(
  () => [props.isOpen, props.voucherNo, props.voucherType],
  ([newOpen, newNo, newType]) => {
    if (newOpen && newNo) {
      currentVoucherNo.value = newNo
      currentVoucherType.value = newType || ''
      voucherHistory.value = []
      fetchVoucher()
    } else if (!newOpen) {
      voucherData.value = null
      error.value = null
    }
  },
  { immediate: true }
)

const isSettlementEntry = computed(() => {
  const t = voucherData.value?.voucher_type || currentVoucherType.value
  return t === 'Broker Payment Entry' || t === 'Broker Receipt Entry'
})

const isSalesVoucher = computed(() => {
  const t = voucherData.value?.voucher_type || currentVoucherType.value
  return t === 'Broker Sales Entry'
})

const isPurchaseVoucher = computed(() => {
  const t = voucherData.value?.voucher_type || currentVoucherType.value
  return t === 'Broker Purchase Entry'
})

const voucherIcon = computed(() => {
  const t = voucherData.value?.voucher_type || currentVoucherType.value
  if (t === 'Broker Payment Entry') return '💳'
  if (t === 'Broker Receipt Entry') return '🧾'
  if (t === 'Broker Sales Entry') return '🏷️'
  return '🛒'
})

const voucherDisplayTitle = computed(() => {
  const t = voucherData.value?.voucher_type || currentVoucherType.value
  if (t === 'Broker Payment Entry') return 'Payment Entry Voucher'
  if (t === 'Broker Receipt Entry') return 'Receipt Entry Voucher'
  if (t === 'Broker Sales Entry') return 'Broker Sales Voucher'
  return 'Broker Purchase Voucher'
})

const voucherTypeBadgeClass = computed(() => {
  const t = voucherData.value?.voucher_type || currentVoucherType.value
  if (t === 'Broker Payment Entry') return 'badge-blue'
  if (t === 'Broker Receipt Entry') return 'badge-green'
  if (t === 'Broker Sales Entry') return 'badge-green'
  return 'badge-blue'
})

const voucherTypeBadgeLabel = computed(() => {
  const t = voucherData.value?.voucher_type || currentVoucherType.value
  if (t === 'Broker Payment Entry') return 'Payment Entry'
  if (t === 'Broker Receipt Entry') return 'Receipt Entry'
  if (t === 'Broker Sales Entry') return 'Sales Voucher'
  return 'Purchase Voucher'
})

const deskUrl = computed(() => {
  if (!currentVoucherNo.value) return ''
  const t = voucherData.value?.voucher_type || currentVoucherType.value
  let doctypeSlug = 'broker-purchase-entry'
  if (t === 'Broker Sales Entry') doctypeSlug = 'broker-sales-entry'
  else if (t === 'Broker Payment Entry') doctypeSlug = 'broker-payment-entry'
  else if (t === 'Broker Receipt Entry') doctypeSlug = 'broker-receipt-entry'
  return `/app/${doctypeSlug}/${currentVoucherNo.value}`
})

const totalQuantity = computed(() => {
  if (!voucherData.value?.items) return 0
  return voucherData.value.items.reduce((sum, itm) => sum + (Number(itm.quantity) || 0), 0)
})

const totalBags = computed(() => {
  if (!voucherData.value?.items) return 0
  return voucherData.value.items.reduce((sum, itm) => sum + (Number(itm.bags) || 0), 0)
})

const fetchVoucher = async () => {
  if (!currentVoucherNo.value) return
  loading.value = true
  error.value = null
  try {
    const res = await getFullVoucher(currentVoucherNo.value, currentVoucherType.value || undefined)
    voucherData.value = res
    if (res.voucher_type) {
      currentVoucherType.value = res.voucher_type
    }
  } catch (err) {
    console.error('Error fetching voucher details:', err)
    error.value = err?.message || 'Failed to retrieve voucher information from database.'
  } finally {
    loading.value = false
  }
}

const switchVoucher = (nextNo, nextType) => {
  if (!nextNo) return
  voucherHistory.value.push({
    voucherNo: currentVoucherNo.value,
    voucherType: currentVoucherType.value,
  })
  currentVoucherNo.value = nextNo
  currentVoucherType.value = nextType || ''
  fetchVoucher()
}

const goBackHistory = () => {
  if (voucherHistory.value.length === 0) return
  const prev = voucherHistory.value.pop()
  currentVoucherNo.value = prev.voucherNo
  currentVoucherType.value = prev.voucherType
  fetchVoucher()
}

const copyVoucherId = async () => {
  if (!currentVoucherNo.value) return
  try {
    await navigator.clipboard.writeText(currentVoucherNo.value)
    copied.value = true
    setTimeout(() => { copied.value = false }, 2000)
  } catch (err) {
    console.error('Failed to copy', err)
  }
}

const printVoucher = () => {
  window.print()
}

const closeModal = () => {
  emit('close')
}

const handleKeyDown = (e) => {
  if (e.key === 'Escape' && props.isOpen) {
    closeModal()
  }
}

onMounted(() => {
  window.addEventListener('keydown', handleKeyDown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
})

const formatMoney = (val) => {
  const num = Number(val) || 0
  if (currencyMode.value === 'USD') {
    return formatUsd(toUsd(num))
  }
  return '₹' + num.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const formatNumber = (val) => {
  const num = Number(val) || 0
  return num.toLocaleString('en-IN', { maximumFractionDigits: 2 })
}
</script>

<style scoped>
.voucher-modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.7);
  backdrop-filter: blur(3px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 99999;
}

.voucher-modal-dialog {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 10px;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.35);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  animation: modalPop 0.15s ease-out;
}

.info-card {
  background: var(--panel);
  padding: 12px 14px;
  border-radius: 8px;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-sm);
}

.info-label {
  font-size: 11px;
  text-transform: uppercase;
  color: var(--muted);
  font-weight: 700;
  letter-spacing: 0.5px;
}

.info-value-main {
  font-size: 14px;
  font-weight: 800;
  color: var(--navy);
  margin-top: 3px;
  word-break: break-word;
}

.info-sub {
  font-size: 11px;
  color: var(--muted);
  margin-top: 2px;
}

.kpi-card {
  background: var(--panel);
  padding: 12px 16px;
  border-radius: 8px;
  border: 1px solid var(--line);
  box-shadow: var(--shadow-sm);
}

.kpi-title {
  font-size: 11px;
  text-transform: uppercase;
  color: var(--muted);
  font-weight: 700;
  letter-spacing: 0.5px;
}

.kpi-value {
  font-size: 19px;
  font-weight: 800;
  color: var(--text);
  margin-top: 4px;
}

.kpi-sub {
  font-size: 11px;
  color: var(--muted);
  margin-top: 2px;
}

.section-card {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 8px;
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.section-card-header {
  padding: 10px 16px;
  background: var(--panel-soft);
  border-bottom: 1px solid var(--line);
}

.btn-copy-mini {
  background: rgba(255, 255, 255, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: #fff;
  font-size: 10.5px;
  padding: 1px 6px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-copy-mini:hover {
  background: rgba(255, 255, 255, 0.25);
}

.btn-link-action {
  background: none;
  border: none;
  padding: 0;
  color: var(--blue);
  font-weight: 700;
  font-family: var(--font-mono);
  cursor: pointer;
  text-decoration: underline;
}

.btn-link-action:hover {
  color: var(--navy);
}

.print-only-header {
  display: none;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

@media print {
  .no-print,
  .modal-overlay:not(.voucher-modal-overlay),
  .navbar,
  .sidebar {
    display: none !important;
  }

  body {
    background: #fff !important;
    color: #000 !important;
  }

  .voucher-modal-overlay {
    position: static !important;
    background: none !important;
    backdrop-filter: none !important;
  }

  .voucher-modal-dialog {
    max-width: 100% !important;
    width: 100% !important;
    box-shadow: none !important;
    border: none !important;
  }

  .modal-header {
    background: #fff !important;
    color: #000 !important;
    border-bottom: 2px solid #000 !important;
  }

  .print-only-header {
    display: block !important;
  }
}
</style>

