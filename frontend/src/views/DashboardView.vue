<template>
  <div id="main-layout">
    <div id="content-area">
      <div style="max-width: 900px; padding: 4px 0 20px;">
        <!-- PRIMARY GATEWAY MENU: DUAL MODULE CHOOSER (BROKERAGE & QUOTATION) -->
        <div class="gateway-dual-menu-card">
          <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; flex-wrap: wrap; gap: 8px;">
            <div style="display: flex; align-items: center; gap: 8px;">
              <span style="font-size: 16px;">🏛️</span>
              <span style="font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.8px; color: #94a3b8; font-weight: 800;">
                Enterprise Gateway Menu · Select Module
              </span>
            </div>
            <span class="badge badge-amber" style="font-size: 10.5px; font-weight: 700;">
              Dual Modules Active
            </span>
          </div>

          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px;">
            <!-- Option 1: Broker Module -->
            <div
              class="gateway-mod-box"
              :class="activeModule === 'broker' ? 'active' : 'clickable'"
              @click="switchModule('broker')"
            >
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div style="display: flex; align-items: center; gap: 10px;">
                  <span style="font-size: 26px;">💼</span>
                  <div>
                    <div style="font-weight: 800; font-size: 14.5px; color: #fff;">Broker Module</div>
                    <div style="font-size: 11px; color: #cbd5e1; margin-top: 1px;">Trading vouchers &amp; settlement desk</div>
                  </div>
                </div>
                <span v-if="activeModule === 'broker'" class="badge badge-green" style="font-size: 10px;">Current</span>
                <span v-else class="btn btn-sm btn-primary" style="font-size: 10.5px; padding: 2px 8px;">Open ↗</span>
              </div>
              <div style="font-size: 10.5px; color: #94a3b8; margin-top: 8px; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 5px;">
                Purchase (F9), Sell (F8), Payment, Receipt, Brokers &amp; Registers
              </div>
            </div>

            <!-- Option 2: Quotation Module -->
            <div
              class="gateway-mod-box"
              :class="activeModule === 'quotation' ? 'active' : 'clickable'"
              @click="switchModule('quotation')"
            >
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div style="display: flex; align-items: center; gap: 10px;">
                  <span style="font-size: 26px;">🚢</span>
                  <div>
                    <div style="font-weight: 800; font-size: 14.5px; color: #fff; display: flex; align-items: center; gap: 6px;">
                      <span>Quotation Module</span>
                      <span class="badge badge-amber" style="font-size: 9.5px;">Custom Items</span>
                    </div>
                    <div style="font-size: 11px; color: #cbd5e1; margin-top: 1px;">Port freight &amp; independent stock</div>
                  </div>
                </div>
                <span v-if="activeModule === 'quotation'" class="badge badge-green" style="font-size: 10px;">Current</span>
                <span v-else class="btn btn-sm btn-primary" style="font-size: 10.5px; padding: 2px 8px;">Open ↗</span>
              </div>
              <div style="font-size: 10.5px; color: #94a3b8; margin-top: 8px; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 5px;">
                Container Types, Ports, Freight Types, Port wise Freight &amp; Stock Master
              </div>
            </div>
          </div>
        </div>

        <!-- ============================================================ -->
        <!-- BROKER MODULE GATEWAY OPTIONS                                -->
        <!-- ============================================================ -->
        <template v-if="activeModule === 'broker'">
        <!-- Header -->
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; flex-wrap: wrap; gap: 10px;">
          <div style="display: flex; align-items: center; gap: 12px;">
            <div style="background: var(--navy); color: #fff; width: 42px; height: 42px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 20px; box-shadow: 0 2px 5px rgba(0,0,0,0.15);">
              ⚖️
            </div>
            <div>
              <h2 style="font-size: 17px; color: var(--navy); margin-bottom: 2px; font-weight: 700;">Gateway of Brokerage Module</h2>
              <p style="font-size: 12.5px; color: var(--muted);">Fast keyboard commodity purchase &amp; sell vouchers with automated broker commission desk</p>
            </div>
          </div>

          <div class="category-toggle-group">
            <button
              type="button"
              class="cat-toggle-btn"
              :class="{ active: activeFilter === 'all' }"
              @click="activeFilter = 'all'"
            >
              All
            </button>
            <button
              type="button"
              class="cat-toggle-btn"
              :class="{ active: activeFilter === 'operations' }"
              @click="activeFilter = 'operations'"
            >
              ⚡ Operations
            </button>
            <button
              type="button"
              class="cat-toggle-btn"
              :class="{ active: activeFilter === 'registers' }"
              @click="activeFilter = 'registers'"
            >
              📋 Registers
            </button>
            <button
              type="button"
              class="cat-toggle-btn"
              :class="{ active: activeFilter === 'masters' }"
              @click="activeFilter = 'masters'"
            >
              🏢 Masters
            </button>
          </div>
        </div>

        <!-- 1. OPERATIONS (Daily Trade Vouchers) -->
        <div v-if="activeFilter === 'all' || activeFilter === 'operations'" class="dashboard-section">
          <div class="section-heading">
            <span class="section-title">⚡ Operations &amp; Vouchers</span>
            <span class="section-tag">Direct Entries</span>
          </div>

          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 16px;">
            <div class="feature-card" @click="router.push('/purchase')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: var(--blue);">Purchase Voucher 🛒</div>
                  <div class="card-title">{{ stats.purchase.count || 0 }} Entries ({{ formatMoney(stats.purchase.total_trade) }})</div>
                  <div class="card-desc">Sole broker entity with auto-applied commission rates</div>
                </div>
                <kbd>F9 / P</kbd>
              </div>
            </div>

            <div class="feature-card" @click="router.push('/sell')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: var(--green);">Sales Voucher 🏷️</div>
                  <div class="card-title">{{ stats.sales.count || 0 }} Entries ({{ formatMoney(stats.sales.total_trade) }})</div>
                  <div class="card-desc">Sales trade entry with auto-price terms &amp; bags count</div>
                </div>
                <kbd>F8 / S</kbd>
              </div>
            </div>

            <div class="feature-card" @click="router.push('/payment')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: #2563eb;">Payment Entry 💳</div>
                  <div class="card-title">Trade Payments</div>
                  <div class="card-desc">Multi-entry installments against purchase vouchers</div>
                </div>
                <kbd>F7</kbd>
              </div>
            </div>

            <div class="feature-card" @click="router.push('/receipt')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: #059669;">Receipt Entry 🧾</div>
                  <div class="card-title">Trade Receipts</div>
                  <div class="card-desc">Multi-entry installments against sales vouchers</div>
                </div>
                <kbd>F6</kbd>
              </div>
            </div>
          </div>
        </div>

        <!-- 2. REGISTERS & AUDIT -->
        <div v-if="activeFilter === 'all' || activeFilter === 'registers'" class="dashboard-section">
          <div class="section-heading">
            <span class="section-title">📋 Trade Registers &amp; Brokerage Audit</span>
            <span class="section-tag">Audit Registers</span>
          </div>

          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 16px;">
            <div class="feature-card" style="border-color: #fde68a; background: #fff8eb;" @click="router.push('/registers?type=SalesOutstanding')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: #b45309;">Sales Outstandings ⚠️</div>
                  <div class="card-title" style="color: #d97706;">{{ formatMoney(outStats.total_brokerage_outstanding) }}</div>
                  <div class="card-desc">{{ outStats.pending_vouchers }} pending · {{ formatMoney(outStats.total_trade_outstanding) }} trade</div>
                </div>
                <kbd style="background: #fff; color: #b45309; border-color: #fde68a;">O</kbd>
              </div>
            </div>

            <div class="feature-card" @click="router.push('/registers?type=Purchase')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: var(--blue);">Purchase Register</div>
                  <div class="card-title">{{ formatMoney(stats.purchase.total_brokerage) }}</div>
                  <div class="card-desc">Purchase commission log</div>
                </div>
                <kbd>P</kbd>
              </div>
            </div>

            <div class="feature-card" @click="router.push('/registers?type=Sales')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: var(--green);">Sales Register</div>
                  <div class="card-title">{{ formatMoney(stats.sales.total_brokerage) }}</div>
                  <div class="card-desc">Sales commission log</div>
                </div>
                <kbd>S</kbd>
              </div>
            </div>

            <div class="feature-card" @click="router.push('/registers?type=Payment')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: #2563eb;">Payment Register 💳</div>
                  <div class="card-title">Outflow Audit</div>
                  <div class="card-desc">Multi-entry settlement audit</div>
                </div>
                <kbd>M</kbd>
              </div>
            </div>

            <div class="feature-card" @click="router.push('/registers?type=Receipt')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: #059669;">Receipt Register 🧾</div>
                  <div class="card-title">Inflow Audit</div>
                  <div class="card-desc">Collection installment audit</div>
                </div>
                <kbd>R</kbd>
              </div>
            </div>

            <div class="feature-card" @click="router.push('/registers')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: var(--teal);">Total Brokerage</div>
                  <div class="card-title">{{ formatMoney((stats.purchase.total_brokerage || 0) + (stats.sales.total_brokerage || 0)) }}</div>
                  <div class="card-desc">Combined audit totals</div>
                </div>
                <kbd>L</kbd>
              </div>
            </div>
          </div>
        </div>

        <!-- 3. MASTERS & CONFIGURATIONS -->
        <div v-if="activeFilter === 'all' || activeFilter === 'masters'" class="dashboard-section">
          <div class="section-heading">
            <span class="section-title">🏢 Master Directories &amp; Date-Wise Rates</span>
            <span class="section-tag">Rate Cards</span>
          </div>

          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 16px;">
            <div class="feature-card" @click="router.push('/brokers')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: var(--navy);">Brokers Directory 👥</div>
                  <div class="card-title">{{ stats.brokers.total || 0 }} Active Brokers</div>
                  <div class="card-desc">🛒 {{ stats.brokers.purchase || 0 }} Purchase · 🏷️ {{ stats.brokers.sales || 0 }} Sell</div>
                </div>
                <kbd>B</kbd>
              </div>
              <div style="margin-top: 10px; border-top: 1px dashed var(--line); padding-top: 6px; display: flex; justify-content: flex-end;">
                <button
                  type="button"
                  class="btn btn-sm btn-primary"
                  style="font-size: 11px; padding: 2px 8px; font-weight: 700;"
                  @click.stop="openGlobalBrokerModal('')"
                >
                  + Add Broker
                </button>
              </div>
            </div>

            <div class="feature-card" @click="router.push('/items')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: var(--teal);">Commodities &amp; Groups 🌾</div>
                  <div class="card-title">Stock Groups &amp; GST</div>
                  <div class="card-desc">Unified brokerage inheritance by Stock Group</div>
                </div>
                <kbd>I</kbd>
              </div>
              <div style="margin-top: 10px; border-top: 1px dashed var(--line); padding-top: 6px; display: flex; justify-content: flex-end; gap: 6px;">
                <button
                  type="button"
                  class="btn btn-sm"
                  style="background: #2563eb; color: #fff; font-size: 11px; padding: 2px 8px; font-weight: 700;"
                  @click.stop="openGlobalItemModal(null)"
                >
                  + Add Item
                </button>
                <button
                  type="button"
                  class="btn btn-sm"
                  style="background: #475569; color: #fff; font-size: 11px; padding: 2px 8px; font-weight: 700;"
                  @click.stop="openGlobalStockGroupModal(null)"
                >
                  + Add Group
                </button>
              </div>
            </div>

            <div class="feature-card" @click="router.push('/rate-configs')">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: var(--amber);">Date-Wise Rate Cards 📅</div>
                  <div class="card-title">Effective Pricing Rules</div>
                  <div class="card-desc">Separate date-effective DocType records</div>
                </div>
                <kbd>R</kbd>
              </div>
              <div style="margin-top: 10px; border-top: 1px dashed var(--line); padding-top: 6px; display: flex; justify-content: flex-end;">
                <button
                  type="button"
                  class="btn btn-sm"
                  style="background: var(--amber); color: #000; font-size: 11px; padding: 2px 8px; font-weight: 700;"
                  @click.stop="openGlobalRateModal('')"
                >
                  + Add Rate Card
                </button>
              </div>
            </div>

            <div class="feature-card" style="border-color: #a7f3d0; background: #ecfdf5;" @click="openDollarConverter">
              <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <div>
                  <div class="card-subtitle" style="color: #059669;">Dollar Converter 💵</div>
                  <div class="card-title" style="color: #047857;">$1 = ₹{{ dollarState.rate.toFixed(2) }} (Live)</div>
                  <div class="card-desc">{{ dollarState.status }} API · {{ currencyMode === 'USD' ? '$ USD Mode' : '₹ INR Mode' }}</div>
                </div>
                <kbd style="background: #fff; color: #047857; border-color: #a7f3d0;">Alt+D / D</kbd>
              </div>
            </div>
          </div>
        </div>

        <!-- Footer Info -->
        <div style="background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 10px 16px; font-size: 12px; color: var(--muted); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
          <div style="display: flex; gap: 18px; flex-wrap: wrap;">
            <div>🏢 <strong>Company:</strong> {{ defaultCompany }}</div>
            <div>👤 <strong>User:</strong> {{ currentUser }}</div>
            <div>🔄 Connected with Frappe DB (Brokerage Module)</div>
          </div>
          <div>
            <kbd>Esc</kbd> Returns to Gateway from any view
          </div>
        </div>
        </template>

        <!-- ============================================================ -->
        <!-- QUOTATION MODULE GATEWAY OPTIONS                             -->
        <!-- ============================================================ -->
        <template v-else>
          <!-- Header -->
          <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; flex-wrap: wrap; gap: 10px;">
            <div style="display: flex; align-items: center; gap: 12px;">
              <div style="background: var(--navy); color: #fff; width: 42px; height: 42px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 20px; box-shadow: 0 2px 5px rgba(0,0,0,0.15);">
                🚢
              </div>
              <div>
                <h2 style="font-size: 17px; color: var(--navy); margin-bottom: 2px; font-weight: 700;">Gateway of Quotation Module</h2>
                <p style="font-size: 12.5px; color: var(--muted);">Port Wise Freight, Container Types &amp; Independent Quotation Stock Masters</p>
              </div>
            </div>

            <div class="category-toggle-group">
              <button
                type="button"
                class="cat-toggle-btn"
                :class="{ active: activeQuotationFilter === 'all' }"
                @click="activeQuotationFilter = 'all'"
              >
                All
              </button>
              <button
                type="button"
                class="cat-toggle-btn"
                :class="{ active: activeQuotationFilter === 'masters' }"
                @click="activeQuotationFilter = 'masters'"
              >
                🏢 Masters
              </button>
              <button
                type="button"
                class="cat-toggle-btn"
                :class="{ active: activeQuotationFilter === 'transactions' }"
                @click="activeQuotationFilter = 'transactions'"
              >
                ⚡ Transactions
              </button>
            </div>
          </div>

          <!-- 1. QUOTATION MASTERS -->
          <div v-if="activeQuotationFilter === 'all' || activeQuotationFilter === 'masters'" class="dashboard-section">
            <div class="section-heading">
              <span class="section-title">🏢 Quotation Masters</span>
              <span class="section-tag">Port &amp; Container Setup</span>
            </div>

            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 16px;">
              <div class="feature-card" @click="router.push('/quotation?tab=container_type')">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                  <div>
                    <div class="card-subtitle" style="color: var(--blue);">Container Type 📦</div>
                    <div class="card-title">{{ quotationCounts.container_types }} Types</div>
                    <div class="card-desc">20 Feet, 40 Feet, 60 Feet specifications</div>
                  </div>
                  <kbd>1</kbd>
                </div>
              </div>

              <div class="feature-card" @click="router.push('/quotation?tab=port_master')">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                  <div>
                    <div class="card-subtitle" style="color: var(--teal);">Port Master ⚓</div>
                    <div class="card-title">{{ quotationCounts.ports }} Ports</div>
                    <div class="card-desc">Mundra, JNPT, Jebel Ali, Colombo, Penang, Bahrain</div>
                  </div>
                  <kbd>2</kbd>
                </div>
              </div>

              <div class="feature-card" @click="router.push('/quotation?tab=container_expenses')">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                  <div>
                    <div class="card-subtitle" style="color: #2563eb;">Container Expenses 💰</div>
                    <div class="card-title">{{ quotationCounts.container_expenses }} Configured</div>
                    <div class="card-desc">Port-wise handling &amp; terminal expenses</div>
                  </div>
                  <kbd>3</kbd>
                </div>
              </div>

              <div class="feature-card" @click="router.push('/quotation?tab=port_freight_type')">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                  <div>
                    <div class="card-subtitle" style="color: var(--amber);">Port Freight Type 🏷️</div>
                    <div class="card-title">{{ quotationCounts.port_freight_types }} Types</div>
                    <div class="card-desc">20 JNPT, 40 JNPT, 20 MUNDRA, 40 MUNDRA, etc.</div>
                  </div>
                  <kbd>4</kbd>
                </div>
              </div>

              <div class="feature-card" @click="router.push('/quotation?tab=port_wise_freight')">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                  <div>
                    <div class="card-subtitle" style="color: var(--navy);">Port wise Freight Master 🗺️</div>
                    <div class="card-title">{{ quotationCounts.port_wise_freights }} Destinations</div>
                    <div class="card-desc">Destination port ocean freight matrices</div>
                  </div>
                  <kbd>5</kbd>
                </div>
              </div>

              <div class="feature-card" @click="router.push('/quotation?tab=stock_master')">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                  <div>
                    <div class="card-subtitle" style="color: var(--green);">Stock Master (Custom Items) 🌾</div>
                    <div class="card-title">{{ quotationCounts.stock_items }} Items</div>
                    <div class="card-desc">Export pulses, grains &amp; seeds (Decoupled from inventory)</div>
                  </div>
                  <kbd>6</kbd>
                </div>
              </div>
            </div>
          </div>

          <!-- 2. QUOTATION TRANSACTIONS -->
          <div v-if="activeQuotationFilter === 'all' || activeQuotationFilter === 'transactions'" class="dashboard-section">
            <div class="section-heading">
              <span class="section-title">⚡ Quotation Transactions</span>
              <span class="section-tag">Rate &amp; Quote Desk</span>
            </div>

            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 16px;">
              <div class="feature-card" @click="router.push('/quotation?tab=stock_master')">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                  <div>
                    <div class="card-subtitle" style="color: var(--amber);">Daily Rate Entry 📈</div>
                    <div class="card-title">Ready for Entries</div>
                    <div class="card-desc">Daily commodity pricing per kg/ton, weights &amp; port freight auto-costing</div>
                  </div>
                  <kbd>T1</kbd>
                </div>
              </div>

              <div class="feature-card" @click="router.push('/quotation?tab=port_wise_freight')">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                  <div>
                    <div class="card-subtitle" style="color: #7c3aed;">Quotation Entry 🧾</div>
                    <div class="card-title">Ready for Entries</div>
                    <div class="card-desc">Multi-port FOB/CIF buyer export quotation calculation</div>
                  </div>
                  <kbd>T2</kbd>
                </div>
              </div>

              <div class="feature-card" style="border-color: #bfdbfe; background: #eff6ff;" @click="router.push('/quotation')">
                <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                  <div>
                    <div class="card-subtitle" style="color: #1d4ed8;">Quotation Overview 📑</div>
                    <div class="card-title" style="color: #1e40af;">Full Workspace</div>
                    <div class="card-desc">Open full Quotation Module overview &amp; master tables</div>
                  </div>
                  <kbd style="background: #fff; color: #1d4ed8; border-color: #bfdbfe;">G</kbd>
                </div>
              </div>
            </div>
          </div>

          <!-- Footer Info -->
          <div style="background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 10px 16px; font-size: 12px; color: var(--muted); display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px;">
            <div style="display: flex; gap: 18px; flex-wrap: wrap;">
              <div>🏢 <strong>Company:</strong> {{ defaultCompany }}</div>
              <div>👤 <strong>User:</strong> {{ currentUser }}</div>
              <div>🛡️ Decoupled Quotation Stock Architecture (Isolated from Brokerage Inventory)</div>
            </div>
            <div>
              <kbd>Esc</kbd> Returns to Gateway from any view
            </div>
          </div>
        </template>
      </div>
    </div>

    <!-- Right-side Gateway MenuPanel -->
    <MenuPanel
      :section-title="activeModule === 'quotation' ? 'Gateway of Quotation' : 'Gateway of Brokerage'"
      :items="menuItems"
      :active-index="activeIndex"
      @select="handleSelect"
    />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useFrappeApi, bootState } from '../composables/useFrappeApi'
import {
  openGlobalBrokerModal,
  openGlobalItemModal,
  openGlobalStockGroupModal,
  openGlobalRateModal,
  showToast
} from '../composables/useKeyboardEngine'
import { useDollarRate, currencyMode, dollarState, openDollarConverter } from '../composables/useDollarRate'
import MenuPanel from '../components/common/MenuPanel.vue'

const router = useRouter()
const route = useRoute()
const { getDashboardSummary, getSalesOutstandingRegister, getQuotationMasters } = useFrappeApi()
const { toUsd, formatUsd } = useDollarRate()

const defaultCompany = computed(() => bootState.defaultCompany || 'Rajendra Narahari Lokhande')
const currentUser = computed(() => bootState.fullName || bootState.user || 'Administrator')

const currencySymbol = computed(() => currencyMode.value === 'USD' ? '$' : '₹')

const formatMoney = (val) => {
  const n = Number(val) || 0
  if (currencyMode.value === 'USD') {
    return `$ ${formatUsd(toUsd(n))}`
  }
  return `₹ ${formatCurrency(n)}`
}

const activeIndex = ref(1)
const activeModule = ref(route.query.module === 'quotation' ? 'quotation' : 'broker')
const activeFilter = ref('all')
const activeQuotationFilter = ref('all')

const quotationCounts = reactive({
  container_types: 0,
  ports: 0,
  container_expenses: 0,
  port_freight_types: 0,
  port_wise_freights: 0,
  stock_items: 0,
})
const quotationLoaded = ref(false)

const loadQuotationStats = async () => {
  try {
    const res = await getQuotationMasters()
    if (res) {
      quotationCounts.container_types = (res.container_types || []).length
      quotationCounts.ports = (res.ports || []).length
      quotationCounts.container_expenses = (res.container_expenses || []).length
      quotationCounts.port_freight_types = (res.port_freight_types || []).length
      quotationCounts.port_wise_freights = (res.port_wise_freights || []).length
      quotationCounts.stock_items = (res.stock_items || []).length
      quotationLoaded.value = true
    }
  } catch (e) {
    console.error('Failed to load quotation stats:', e)
  }
}

const switchModule = (mod) => {
  if (activeModule.value === mod) return
  activeModule.value = mod
  activeIndex.value = 1
  if (mod === 'quotation' && !quotationLoaded.value) {
    loadQuotationStats()
  }
}

const stats = reactive({
  brokers: { total: 0, purchase: 0, sales: 0 },
  purchase: { count: 0, total_trade: 0, total_brokerage: 0 },
  sales: { count: 0, total_trade: 0, total_brokerage: 0 },
})

const outStats = reactive({
  total_trade_outstanding: 0,
  total_brokerage_outstanding: 0,
  pending_vouchers: 0,
})

const loadStats = async () => {
  try {
    const data = await getDashboardSummary()
    if (data) {
      stats.brokers = data.brokers || stats.brokers
      stats.purchase = data.purchase || stats.purchase
      stats.sales = data.sales || stats.sales
    }

    const outData = await getSalesOutstandingRegister({ limit: 1 })
    if (outData && outData.summary) {
      outStats.total_trade_outstanding = outData.summary.total_trade_outstanding || 0
      outStats.total_brokerage_outstanding = outData.summary.total_brokerage_outstanding || 0
      outStats.pending_vouchers = outData.summary.pending_vouchers || 0
    }
  } catch (e) {
    console.error('Failed to load dashboard stats:', e)
  }
}

const formatCurrency = (val) => {
  const n = Number(val) || 0
  return n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

// Right-Side Gateway Menu Items
const brokerMenuItems = [
  // 1. OPERATIONS
  { isHeader: true, label: '⚡ OPERATIONS' },
  { key: 'P', label: 'Purchase Voucher Entry (F9)', action: () => router.push('/purchase') },
  { key: 'S', label: 'Sales Voucher Entry (F8)', action: () => router.push('/sell') },
  { key: 'F7', label: 'Payment Voucher Entry (F7)', action: () => router.push('/payment') },
  { key: 'F6', label: 'Receipt Voucher Entry (F6)', action: () => router.push('/receipt') },

  // 2. REGISTERS
  { isHeader: true, label: '📋 REGISTERS' },
  { key: 'O', label: 'Sales Outstanding Register (Due)', action: () => router.push('/registers?type=SalesOutstanding') },
  { key: 'M', label: 'Payment Register', action: () => router.push('/registers?type=Payment') },
  { key: 'R', label: 'Receipt Register', action: () => router.push('/registers?type=Receipt') },
  { key: 'U', label: 'Purchase Register', action: () => router.push('/registers?type=Purchase') },
  { key: 'K', label: 'Sales Register', action: () => router.push('/registers?type=Sales') },
  { key: 'L', label: 'All Trade Registers', action: () => router.push('/registers') },

  // 3. MASTERS
  { isHeader: true, label: '🏢 MASTERS' },
  { key: 'B', label: 'Brokers Directory', action: () => router.push('/brokers') },
  { key: 'I', label: 'Commodities & Stock Groups', action: () => router.push('/items') },
  { key: 'N', label: '+ New Broker (Full Screen)', action: () => openGlobalBrokerModal('') },
  { key: 'T', label: 'Date-Wise Rate Configs', action: () => router.push('/rate-configs') },
  { key: 'C', label: '+ New Rate Card', action: () => openGlobalRateModal('') },
  { key: 'D', label: 'Dollar Converter & Rates', action: () => openDollarConverter() },

  // 4. SYSTEM
  { isHeader: true, label: '⚙️ SYSTEM' },
  { key: 'F2', label: 'Set Working Date', action: () => { window.dispatchEvent(new KeyboardEvent('keydown', { key: 'F2' })) } },
  { key: 'F1', label: 'Help & Shortcuts Guide', action: () => { window.dispatchEvent(new KeyboardEvent('keydown', { key: 'F1' })) } },
  { key: 'Q', label: 'Refresh Dashboard', action: () => { loadStats(); showToast('Dashboard refreshed') } },
]

const quotationMenuItems = [
  // 1. QUOTATION MASTERS
  { isHeader: true, label: '🏢 QUOTATION MASTERS' },
  { key: '1', label: 'Container Type', action: () => router.push('/quotation?tab=container_type') },
  { key: '2', label: 'Port Master', action: () => router.push('/quotation?tab=port_master') },
  { key: '3', label: 'Container Expenses', action: () => router.push('/quotation?tab=container_expenses') },
  { key: '4', label: 'Port Freight Type', action: () => router.push('/quotation?tab=port_freight_type') },
  { key: '5', label: 'Port wise Freight Master', action: () => router.push('/quotation?tab=port_wise_freight') },
  { key: '6', label: 'Stock Master (Custom Items)', action: () => router.push('/quotation?tab=stock_master') },

  // 2. TRANSACTIONS
  { isHeader: true, label: '⚡ TRANSACTIONS' },
  { key: 'T1', label: 'Daily Rate Entry', action: () => router.push('/quotation?tab=stock_master') },
  { key: 'T2', label: 'Quotation Entry', action: () => router.push('/quotation?tab=port_wise_freight') },
  { key: 'G', label: 'Full Quotation Workspace', action: () => router.push('/quotation') },

  // 3. SYSTEM
  { isHeader: true, label: '⚙️ SYSTEM' },
  { key: 'B', label: 'Switch to Broker Module', action: () => switchModule('broker') },
  { key: 'F2', label: 'Set Working Date', action: () => { window.dispatchEvent(new KeyboardEvent('keydown', { key: 'F2' })) } },
  { key: 'F1', label: 'Help & Shortcuts Guide', action: () => { window.dispatchEvent(new KeyboardEvent('keydown', { key: 'F1' })) } },
  { key: 'Q', label: 'Refresh Masters', action: () => { loadQuotationStats(); showToast('Quotation masters refreshed') } },
]

const menuItems = computed(() => (activeModule.value === 'quotation' ? quotationMenuItems : brokerMenuItems))

const handleSelect = (idx) => {
  const items = menuItems.value
  if (!items[idx] || items[idx].isHeader) return
  activeIndex.value = idx
  items[idx].action()
}

const handleKeyDown = (e) => {
  if (['INPUT', 'TEXTAREA', 'SELECT'].includes(e.target.tagName)) return

  if (e.key === 'd' || e.key === 'D') {
    e.preventDefault()
    openDollarConverter()
    return
  }

  const items = menuItems.value
  if (e.key === 'ArrowDown') {
    e.preventDefault()
    let next = (activeIndex.value + 1) % items.length
    while (items[next].isHeader) {
      next = (next + 1) % items.length
    }
    activeIndex.value = next
  } else if (e.key === 'ArrowUp') {
    e.preventDefault()
    let prev = (activeIndex.value - 1 + items.length) % items.length
    while (items[prev].isHeader) {
      prev = (prev - 1 + items.length) % items.length
    }
    activeIndex.value = prev
  } else if (e.key === 'Enter') {
    e.preventDefault()
    handleSelect(activeIndex.value)
  }
}

onMounted(() => {
  loadStats()
  if (activeModule.value === 'quotation') {
    loadQuotationStats()
  }
  window.addEventListener('keydown', handleKeyDown)
  window.addEventListener('broker-master-updated', loadStats)
  window.addEventListener('rate-config-updated', loadStats)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
  window.removeEventListener('broker-master-updated', loadStats)
  window.removeEventListener('rate-config-updated', loadStats)
})
</script>

<style scoped>
.dashboard-section {
  margin-bottom: 14px;
}

.section-heading {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.section-title {
  font-size: 12.5px;
  font-weight: 700;
  color: var(--navy);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.section-tag {
  font-size: 10px;
  font-weight: 700;
  background: var(--blue-soft);
  color: var(--blue);
  padding: 1px 6px;
  border-radius: 3px;
}

.category-toggle-group {
  display: flex;
  gap: 3px;
  background: var(--panel-soft);
  padding: 2px;
  border-radius: 5px;
  border: 1px solid var(--line);
}

.cat-toggle-btn {
  padding: 4px 10px;
  font-size: 11.5px;
  font-weight: 600;
  border-radius: 4px;
  border: none;
  background: transparent;
  color: var(--muted);
  cursor: pointer;
  transition: all 0.12s ease;
}

.cat-toggle-btn:hover {
  color: var(--navy);
}

.cat-toggle-btn.active {
  background: #ffffff;
  color: var(--blue);
  box-shadow: 0 1px 2px rgba(0,0,0,0.06);
}

body.dark-mode .cat-toggle-btn.active {
  background: #1e293b;
  color: #60a5fa;
}

.gateway-dual-menu-card {
  background: linear-gradient(135deg, #0b1d38 0%, #132b4e 100%);
  border-radius: 10px;
  padding: 16px 18px;
  color: #fff;
  margin-bottom: 20px;
  box-shadow: var(--shadow-md);
  border: 1px solid rgba(255, 255, 255, 0.12);
}

.gateway-mod-box {
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 8px;
  padding: 12px 14px;
  transition: all 0.2s ease;
}

.gateway-mod-box.active {
  background: rgba(37, 99, 235, 0.2);
  border: 2px solid #3b82f6;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
}

.gateway-mod-box.clickable {
  cursor: pointer;
}

.gateway-mod-box.clickable:hover {
  background: rgba(255, 255, 255, 0.12);
  border-color: #38bdf8;
  transform: translateY(-1px);
}
</style>
