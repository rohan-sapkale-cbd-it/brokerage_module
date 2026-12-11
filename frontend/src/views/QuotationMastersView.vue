<template>
  <div id="main-layout">
    <div id="content-area">
      <div style="max-width: 1240px; padding: 4px 0 30px;">
        <!-- Top Module Header & Switcher Banner -->
        <div class="quotation-header-card">
          <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 14px;">
            <div style="display: flex; align-items: center; gap: 14px;">
              <div class="module-avatar-icon">
                🚢
              </div>
              <div>
                <div style="display: flex; align-items: center; gap: 10px;">
                  <h1 style="font-size: 20px; font-weight: 800; color: #fff; margin: 0; letter-spacing: 0.3px;">
                    Quotation Module — Gateway &amp; Masters
                  </h1>
                  <span class="badge badge-amber" style="font-size: 11px; font-weight: 700;">
                    Tally Prime Enterprise Edition
                  </span>
                </div>
                <div style="font-size: 12.5px; color: #cbd5e1; margin-top: 4px;">
                  Port Wise Freight, Container Types &amp; Independent Quotation Stock Masters
                </div>
              </div>
            </div>

            <!-- Module Switcher Pill -->
            <div class="module-switcher-box">
              <span class="switcher-label">ACTIVE MODULE:</span>
              <router-link to="/" class="switcher-btn">
                <span>💼 Broker Module</span>
              </router-link>
              <span class="switcher-btn active">
                <span>🚢 Quotation Module</span>
              </span>
            </div>
          </div>

          <!-- Crucial Isolation Alert Banner -->
          <div class="isolation-notice-banner">
            <div style="display: flex; align-items: flex-start; gap: 10px;">
              <span style="font-size: 20px;">🛡️</span>
              <div>
                <strong style="color: #fff; font-size: 13px;">Decoupled Quotation Stock Architecture:</strong>
                <p style="margin: 2px 0 0; font-size: 12px; color: #e2e8f0; line-height: 1.45;">
                  Stock Items in this Quotation Module are custom commodity items maintained specifically for export rate calculation and freight costing.
                  They are <strong>strictly isolated and NOT connected to Brokerage inventory items, stock valuations, or general ledgers</strong>.
                </p>
              </div>
            </div>
          </div>
        </div>

        <!-- Master Tabs Navigation Bar (Matching Tally Custom Menu) -->
        <div class="quotation-nav-tabs">
          <button
            type="button"
            class="q-tab-btn"
            :class="{ active: currentTab === 'overview' }"
            @click="currentTab = 'overview'"
          >
            <span>📑 Gateway Overview</span>
          </button>

          <button
            type="button"
            class="q-tab-btn"
            :class="{ active: currentTab === 'container_type' }"
            @click="currentTab = 'container_type'"
          >
            <span>📦 Container Type</span>
            <span class="count-pill">{{ masters.container_types.length }}</span>
          </button>

          <button
            type="button"
            class="q-tab-btn"
            :class="{ active: currentTab === 'port_master' }"
            @click="currentTab = 'port_master'"
          >
            <span>⚓ Port Master</span>
            <span class="count-pill">{{ masters.ports.length }}</span>
          </button>

          <button
            type="button"
            class="q-tab-btn"
            :class="{ active: currentTab === 'container_expenses' }"
            @click="currentTab = 'container_expenses'"
          >
            <span>💰 Container Expenses</span>
            <span class="count-pill">{{ masters.container_expenses.length }}</span>
          </button>

          <button
            type="button"
            class="q-tab-btn"
            :class="{ active: currentTab === 'port_freight_type' }"
            @click="currentTab = 'port_freight_type'"
          >
            <span>🏷️ Port Freight Type</span>
            <span class="count-pill">{{ masters.port_freight_types.length }}</span>
          </button>

          <button
            type="button"
            class="q-tab-btn"
            :class="{ active: currentTab === 'port_wise_freight' }"
            @click="currentTab = 'port_wise_freight'"
          >
            <span>🗺️ Port wise Freight Master</span>
            <span class="count-pill">{{ masters.port_wise_freights.length }}</span>
          </button>

          <button
            type="button"
            class="q-tab-btn"
            :class="{ active: currentTab === 'stock_master' }"
            @click="currentTab = 'stock_master'"
          >
            <span>🌾 Stock Master (Custom Items)</span>
            <span class="count-pill">{{ masters.stock_items.length }}</span>
          </button>
        </div>

        <!-- Loading State -->
        <div v-if="loading" style="padding: 60px; text-align: center; color: var(--muted);">
          <div style="font-size: 32px; animation: spin 1s linear infinite; display: inline-block;">⏳</div>
          <div style="font-weight: 700; margin-top: 10px;">Loading Quotation Module Masters...</div>
        </div>

        <div v-else>
          <!-- ======================================================== -->
          <!-- TAB 0: GATEWAY OVERVIEW (TALLY DUAL-MODULE MENU GLANCE)   -->
          <!-- ======================================================== -->
          <div v-if="currentTab === 'overview'">
            <!-- Tally-style Visual Custom Menu -->
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; margin-bottom: 24px;">
              <!-- Left Card: Quotation Masters -->
              <div class="overview-group-card">
                <div class="overview-group-header">
                  <span style="font-size: 16px;">🏢</span>
                  <div>
                    <h3 style="margin: 0; font-size: 15px; font-weight: 800; color: var(--navy);">QUOTATION MASTERS</h3>
                    <div style="font-size: 11.5px; color: var(--muted);">Foundational port, container &amp; freight parameters</div>
                  </div>
                </div>

                <div class="menu-items-list">
                  <div class="menu-row-item" @click="currentTab = 'container_type'">
                    <div style="display: flex; align-items: center; gap: 10px;">
                      <span class="row-badge">1</span>
                      <div>
                        <div class="row-title">Container Type</div>
                        <div class="row-sub">20 Feet, 40 Feet, 60 Feet specifications</div>
                      </div>
                    </div>
                    <span class="badge badge-blue">{{ masters.container_types.length }} Types</span>
                  </div>

                  <div class="menu-row-item" @click="currentTab = 'port_master'">
                    <div style="display: flex; align-items: center; gap: 10px;">
                      <span class="row-badge">2</span>
                      <div>
                        <div class="row-title">Port Master</div>
                        <div class="row-sub">Mundra, JNPT, Jebel Ali, Colombo, Penang, Bahrain</div>
                      </div>
                    </div>
                    <span class="badge badge-blue">{{ masters.ports.length }} Ports</span>
                  </div>

                  <div class="menu-row-item" @click="currentTab = 'container_expenses'">
                    <div style="display: flex; align-items: center; gap: 10px;">
                      <span class="row-badge">3</span>
                      <div>
                        <div class="row-title">Container Expenses</div>
                        <div class="row-sub">Port-wise handling &amp; terminal expenses</div>
                      </div>
                    </div>
                    <span class="badge badge-blue">{{ masters.container_expenses.length }} Configured</span>
                  </div>

                  <div class="menu-row-item" @click="currentTab = 'port_freight_type'">
                    <div style="display: flex; align-items: center; gap: 10px;">
                      <span class="row-badge">4</span>
                      <div>
                        <div class="row-title">Port Freight Type</div>
                        <div class="row-sub">20 JNPT, 40 JNPT, 20 MUNDRA, 40 MUNDRA, etc.</div>
                      </div>
                    </div>
                    <span class="badge badge-blue">{{ masters.port_freight_types.length }} Types</span>
                  </div>

                  <div class="menu-row-item" @click="currentTab = 'port_wise_freight'">
                    <div style="display: flex; align-items: center; gap: 10px;">
                      <span class="row-badge">5</span>
                      <div>
                        <div class="row-title">Port wise Freight Master</div>
                        <div class="row-sub">Destination port ocean freight matrices</div>
                      </div>
                    </div>
                    <span class="badge badge-blue">{{ masters.port_wise_freights.length }} Destinations</span>
                  </div>

                  <div class="menu-row-item" @click="currentTab = 'stock_master'">
                    <div style="display: flex; align-items: center; gap: 10px;">
                      <span class="row-badge">6</span>
                      <div>
                        <div class="row-title">Stock Master (Custom Items)</div>
                        <div class="row-sub">Export pulses, grains &amp; seeds (Decoupled from inventory)</div>
                      </div>
                    </div>
                    <span class="badge badge-green">{{ masters.stock_items.length }} Items</span>
                  </div>
                </div>
              </div>

              <!-- Right Card: Quotation Transactions Preview -->
              <div class="overview-group-card">
                <div class="overview-group-header">
                  <span style="font-size: 16px;">⚡</span>
                  <div>
                    <h3 style="margin: 0; font-size: 15px; font-weight: 800; color: var(--navy);">QUOTATION TRANSACTIONS</h3>
                    <div style="font-size: 11.5px; color: var(--muted);">Daily rate calculation &amp; buyer quotation desk</div>
                  </div>
                </div>

                <div class="menu-items-list">
                  <div class="menu-row-item highlight" @click="currentTab = 'stock_master'">
                    <div style="display: flex; align-items: center; gap: 10px;">
                      <span class="row-badge gold">T1</span>
                      <div>
                        <div class="row-title">Daily Rate Entry</div>
                        <div class="row-sub">Daily commodity pricing per kg/ton, weights &amp; port freight auto-costing</div>
                      </div>
                    </div>
                    <span class="badge badge-amber">Ready for Entries</span>
                  </div>

                  <div class="menu-row-item highlight" @click="currentTab = 'port_wise_freight'">
                    <div style="display: flex; align-items: center; gap: 10px;">
                      <span class="row-badge gold">T2</span>
                      <div>
                        <div class="row-title">Quotation Entry</div>
                        <div class="row-sub">Multi-port FOB/CIF buyer export quotation calculation</div>
                      </div>
                    </div>
                    <span class="badge badge-purple">Ready for Entries</span>
                  </div>
                </div>

                <!-- Brokerage Module Quick Bridge Card -->
                <div style="margin-top: 18px; padding: 14px; background: var(--panel-soft); border-radius: 8px; border: 1px solid var(--line);">
                  <div style="font-size: 12px; font-weight: 800; color: var(--navy); text-transform: uppercase;">
                    Need Brokerage Trading Desk?
                  </div>
                  <p style="font-size: 12px; color: var(--muted); margin: 4px 0 10px;">
                    Switch back to Broker Module for commodity purchase/sales vouchers, multi-entry installment settlements, and broker commission registers.
                  </p>
                  <router-link to="/" class="btn btn-secondary btn-sm" style="font-weight: 700; width: 100%; justify-content: center;">
                    💼 Switch to Brokerage Module
                  </router-link>
                </div>
              </div>
            </div>
          </div>

          <!-- ======================================================== -->
          <!-- MASTER 1: CONTAINER TYPE                                 -->
          <!-- ======================================================== -->
          <div v-else-if="currentTab === 'container_type'">
            <div class="master-pane-header">
              <div>
                <h2 class="master-pane-title">📦 Container Type Master</h2>
                <div class="master-pane-sub">Standard cargo container dimensions and capacity specifications</div>
              </div>
              <button type="button" class="btn btn-primary btn-sm" @click="openContainerModal()">
                + Add Container Type
              </button>
            </div>

            <div class="master-table-wrapper">
              <table class="data-table">
                <thead>
                  <tr>
                    <th style="width: 60px; text-align: center;">Sr No</th>
                    <th>Container Type</th>
                    <th>Description</th>
                    <th style="text-align: center; width: 110px;">Status</th>
                    <th style="text-align: center; width: 120px;">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="masters.container_types.length === 0">
                    <td colspan="5" style="text-align: center; padding: 24px; color: var(--muted);">
                      No container types configured.
                    </td>
                  </tr>
                  <tr v-for="(ct, idx) in masters.container_types" :key="ct.name">
                    <td style="text-align: center; font-weight: 700; color: var(--muted);">{{ idx + 1 }}</td>
                    <td style="font-weight: 800; color: var(--navy); font-size: 14px;">{{ ct.container_type }}</td>
                    <td style="color: var(--muted);">{{ ct.description || '—' }}</td>
                    <td style="text-align: center;">
                      <span class="badge" :class="ct.is_active ? 'badge-green' : 'badge-amber'">
                        {{ ct.is_active ? 'Active' : 'Inactive' }}
                      </span>
                    </td>
                    <td style="text-align: center;">
                      <button type="button" class="btn-action-mini" @click="openContainerModal(ct)">✏️ Edit</button>
                      <button type="button" class="btn-action-mini red" @click="removeContainerType(ct.name)">🗑️</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- ======================================================== -->
          <!-- MASTER 2: PORT MASTER                                    -->
          <!-- ======================================================== -->
          <div v-else-if="currentTab === 'port_master'">
            <div class="master-pane-header">
              <div>
                <h2 class="master-pane-title">⚓ Port Master</h2>
                <div class="master-pane-sub">Domestic loading ports and international discharge destination ports</div>
              </div>
              <button type="button" class="btn btn-primary btn-sm" @click="openPortModal()">
                + Add Port
              </button>
            </div>

            <div class="master-table-wrapper">
              <table class="data-table">
                <thead>
                  <tr>
                    <th style="width: 60px; text-align: center;">Sr No</th>
                    <th>Port Name</th>
                    <th>Country Name</th>
                    <th style="text-align: center; width: 110px;">Status</th>
                    <th style="text-align: center; width: 120px;">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="masters.ports.length === 0">
                    <td colspan="5" style="text-align: center; padding: 24px; color: var(--muted);">
                      No ports configured.
                    </td>
                  </tr>
                  <tr v-for="(p, idx) in masters.ports" :key="p.name">
                    <td style="text-align: center; font-weight: 700; color: var(--muted);">{{ idx + 1 }}</td>
                    <td style="font-weight: 800; color: var(--navy); font-size: 14px;">{{ p.port_name }}</td>
                    <td>
                      <span class="badge badge-purple" style="font-size: 11px;">
                        🌐 {{ p.country_name }}
                      </span>
                    </td>
                    <td style="text-align: center;">
                      <span class="badge" :class="p.is_active ? 'badge-green' : 'badge-amber'">
                        {{ p.is_active ? 'Active' : 'Inactive' }}
                      </span>
                    </td>
                    <td style="text-align: center;">
                      <button type="button" class="btn-action-mini" @click="openPortModal(p)">✏️ Edit</button>
                      <button type="button" class="btn-action-mini red" @click="removePort(p.name)">🗑️</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- ======================================================== -->
          <!-- MASTER 3: CONTAINER EXPENSES                             -->
          <!-- ======================================================== -->
          <div v-else-if="currentTab === 'container_expenses'">
            <div class="master-pane-header">
              <div>
                <h2 class="master-pane-title">💰 Container Expenses</h2>
                <div class="master-pane-sub">Terminal handling &amp; operational expenses per container size per port</div>
              </div>
              <button type="button" class="btn btn-primary btn-sm" @click="openExpenseModal()">
                + Configure Expenses
              </button>
            </div>

            <div class="master-table-wrapper">
              <table class="data-table">
                <thead>
                  <tr>
                    <th style="width: 60px; text-align: center;">Sr No</th>
                    <th>Port</th>
                    <th style="text-align: right; min-width: 130px;">20 Feet Expense</th>
                    <th style="text-align: right; min-width: 130px;">40 Feet Expense</th>
                    <th style="text-align: right; min-width: 130px;">60 Feet Expense</th>
                    <th>Currency</th>
                    <th style="text-align: center; width: 120px;">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="masters.container_expenses.length === 0">
                    <td colspan="7" style="text-align: center; padding: 24px; color: var(--muted);">
                      No container expenses configured.
                    </td>
                  </tr>
                  <tr v-for="(exp, idx) in masters.container_expenses" :key="exp.name">
                    <td style="text-align: center; font-weight: 700; color: var(--muted);">{{ idx + 1 }}</td>
                    <td style="font-weight: 800; color: var(--navy); font-size: 14px;">{{ exp.port }}</td>
                    <td style="text-align: right; font-weight: 700; color: var(--blue);">
                      {{ formatCurrency(exp.expense_20_ft) }}
                    </td>
                    <td style="text-align: right; font-weight: 700; color: var(--blue);">
                      {{ formatCurrency(exp.expense_40_ft) }}
                    </td>
                    <td style="text-align: right; font-weight: 700; color: var(--blue);">
                      {{ formatCurrency(exp.expense_60_ft) }}
                    </td>
                    <td>
                      <span class="badge badge-blue" style="font-size: 10px;">{{ exp.currency || 'INR' }}</span>
                    </td>
                    <td style="text-align: center;">
                      <button type="button" class="btn-action-mini" @click="openExpenseModal(exp)">✏️ Edit</button>
                      <button type="button" class="btn-action-mini red" @click="removeExpense(exp.name)">🗑️</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- ======================================================== -->
          <!-- MASTER 4: PORT FREIGHT TYPE                              -->
          <!-- ======================================================== -->
          <div v-else-if="currentTab === 'port_freight_type'">
            <div class="master-pane-header">
              <div>
                <h2 class="master-pane-title">🏷️ Port Freight Type Master</h2>
                <div class="master-pane-sub">Freight lane classifications combining container size and origin port (e.g. 20 JNPT, 40 JNPT)</div>
              </div>
              <button type="button" class="btn btn-primary btn-sm" @click="openPftModal()">
                + Add Port Freight Type
              </button>
            </div>

            <div class="master-table-wrapper">
              <table class="data-table">
                <thead>
                  <tr>
                    <th style="width: 60px; text-align: center;">Sr No</th>
                    <th>Port Freight Name</th>
                    <th style="text-align: center; width: 110px;">Status</th>
                    <th style="text-align: center; width: 120px;">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="masters.port_freight_types.length === 0">
                    <td colspan="4" style="text-align: center; padding: 24px; color: var(--muted);">
                      No port freight types configured.
                    </td>
                  </tr>
                  <tr v-for="(pft, idx) in masters.port_freight_types" :key="pft.name">
                    <td style="text-align: center; font-weight: 700; color: var(--muted);">{{ idx + 1 }}</td>
                    <td style="font-weight: 800; color: var(--navy); font-size: 14px; font-family: var(--font-mono);">
                      {{ pft.port_freight_name }}
                    </td>
                    <td style="text-align: center;">
                      <span class="badge" :class="pft.is_active ? 'badge-green' : 'badge-amber'">
                        {{ pft.is_active ? 'Active' : 'Inactive' }}
                      </span>
                    </td>
                    <td style="text-align: center;">
                      <button type="button" class="btn-action-mini" @click="openPftModal(pft)">✏️ Edit</button>
                      <button type="button" class="btn-action-mini red" @click="removePft(pft.name)">🗑️</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- ======================================================== -->
          <!-- MASTER 5: PORT WISE FREIGHT MASTER (RATE MATRICES)        -->
          <!-- ======================================================== -->
          <div v-else-if="currentTab === 'port_wise_freight'">
            <div class="master-pane-header">
              <div>
                <h2 class="master-pane-title">🗺️ Port wise Freight Master</h2>
                <div class="master-pane-sub">Destination port ocean freight matrices across origin ports &amp; container types</div>
              </div>
              <button type="button" class="btn btn-primary btn-sm" @click="openPwfModal()">
                + Configure Port Rates
              </button>
            </div>

            <div class="master-table-wrapper">
              <table class="data-table">
                <thead>
                  <tr>
                    <th style="width: 60px; text-align: center;">Sr No</th>
                    <th>Port Name</th>
                    <th>Country</th>
                    <th style="text-align: center; width: 90px;">Log</th>
                    <th>Configured Freight Lanes</th>
                    <th style="text-align: center; width: 140px;">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="masters.port_wise_freights.length === 0">
                    <td colspan="6" style="text-align: center; padding: 24px; color: var(--muted);">
                      No port-wise freight rates configured.
                    </td>
                  </tr>
                  <tr v-for="(pwf, idx) in masters.port_wise_freights" :key="pwf.name">
                    <td style="text-align: center; font-weight: 700; color: var(--muted);">{{ idx + 1 }}</td>
                    <td style="font-weight: 800; color: var(--navy); font-size: 14px;">
                      {{ pwf.port }}
                    </td>
                    <td>
                      <span class="badge badge-purple">{{ pwf.country }}</span>
                    </td>
                    <td style="text-align: center;">
                      <span class="badge badge-green">{{ pwf.has_log ? 'Yes' : 'No' }}</span>
                    </td>
                    <td>
                      <div style="display: flex; flex-wrap: wrap; gap: 4px;">
                        <span
                          v-for="r in (pwf.rates || []).slice(0, 4)"
                          :key="r.freight_type"
                          class="badge badge-blue"
                          style="font-size: 10px;"
                        >
                          {{ r.freight_type }}: ${{ r.freight }}
                        </span>
                        <span v-if="(pwf.rates || []).length > 4" class="badge" style="font-size: 10px;">
                          +{{ pwf.rates.length - 4 }} more
                        </span>
                      </div>
                    </td>
                    <td style="text-align: center;">
                      <button type="button" class="btn-action-mini" @click="openPwfMatrixDetail(pwf)">
                        👁️ Rate Matrix
                      </button>
                      <button type="button" class="btn-action-mini red" @click="removePwf(pwf.name)">
                        🗑️
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- Detailed Rate Matrix Modal matching Image 8 -->
            <div v-if="activePwfMatrix" class="modal-overlay" @click.self="activePwfMatrix = null">
              <div class="modal-box" style="max-width: 680px; width: 95%;">
                <div class="modal-header" style="background: var(--navy-deep); color: #fff; padding: 12px 18px; display: flex; justify-content: space-between; align-items: center;">
                  <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="font-size: 18px;">⚓</span>
                    <span style="font-size: 16px; font-weight: 800;">
                      Port Name : {{ activePwfMatrix.port }} ({{ activePwfMatrix.country }})
                    </span>
                  </div>
                  <button type="button" class="btn btn-sm btn-secondary" style="background: rgba(255,255,255,0.2); border: none; color: #fff;" @click="activePwfMatrix = null">
                    ✕
                  </button>
                </div>

                <div style="padding: 16px; max-height: 70vh; overflow-y: auto;">
                  <table class="data-table" style="margin: 0; width: 100%;">
                    <thead>
                      <tr style="background: var(--panel-soft);">
                        <th style="width: 50px; text-align: center;">Sr No</th>
                        <th>Freight Type</th>
                        <th style="text-align: right; min-width: 140px;">Freight ($ / ₹)</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="(r, rIdx) in activePwfMatrix.rates" :key="r.freight_type">
                        <td style="text-align: center; font-weight: 700; color: var(--muted);">{{ rIdx + 1 }}</td>
                        <td style="font-weight: 800; color: var(--navy); font-family: var(--font-mono);">
                          {{ r.freight_type }}
                        </td>
                        <td style="text-align: right;">
                          <input
                            v-model.number="r.freight"
                            type="number"
                            step="any"
                            class="input-sm"
                            style="text-align: right; font-weight: 700; width: 120px;"
                          />
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>

                <div class="modal-footer" style="padding: 12px 18px; background: var(--panel); border-top: 1px solid var(--line); display: flex; justify-content: flex-end; gap: 8px;">
                  <button type="button" class="btn btn-secondary btn-sm" @click="activePwfMatrix = null">
                    Cancel
                  </button>
                  <button type="button" class="btn btn-primary btn-sm" @click="savePwfMatrixRates()">
                    💾 Save Freight Rates
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- ======================================================== -->
          <!-- MASTER 6: STOCK MASTER (CUSTOM QUOTATION ITEMS)          -->
          <!-- ======================================================== -->
          <div v-else-if="currentTab === 'stock_master'">
            <div class="master-pane-header" style="flex-wrap: wrap; gap: 12px;">
              <div>
                <div style="display: flex; align-items: center; gap: 8px;">
                  <h2 class="master-pane-title">🌾 Stock Master (Custom Quotation Items)</h2>
                  <span class="badge badge-green" style="font-size: 11px;">
                    ✅ Independent Quotation Catalog
                  </span>
                </div>
                <div class="master-pane-sub">
                  Commodities maintained exclusively for rate quoting. Decoupled from Brokerage inventory &amp; general ledgers.
                </div>
              </div>

              <div style="display: flex; gap: 8px;">
                <button type="button" class="btn btn-primary btn-sm" @click="openStockItemModal()">
                  + Add Product Item
                </button>
              </div>
            </div>

            <!-- Group Filter & Instant Search Bar -->
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; flex-wrap: wrap; gap: 10px;">
              <div class="sorting-pills-row">
                <button
                  type="button"
                  class="sort-pill"
                  :class="{ active: selectedSortFilter === 'all' }"
                  @click="selectedSortFilter = 'all'"
                >
                  All ({{ masters.stock_items.length }})
                </button>
                <button
                  v-for="grp in sortingGroups"
                  :key="grp.id"
                  type="button"
                  class="sort-pill"
                  :class="{ active: selectedSortFilter === grp.id }"
                  @click="selectedSortFilter = grp.id"
                >
                  {{ grp.label }}
                </button>
              </div>

              <div style="position: relative; width: 260px;">
                <input
                  v-model="stockItemSearch"
                  type="text"
                  placeholder="🔍 Search custom items..."
                  class="input-sm"
                  style="width: 100%; border-radius: 6px;"
                />
              </div>
            </div>

            <div class="master-table-wrapper">
              <table class="data-table">
                <thead>
                  <tr>
                    <th style="width: 60px; text-align: center;">Sr No</th>
                    <th>Product Name</th>
                    <th style="text-align: center; width: 140px;">Sorting Number</th>
                    <th style="text-align: center; width: 110px;">Status</th>
                    <th style="text-align: center; width: 120px;">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-if="filteredStockItems.length === 0">
                    <td colspan="5" style="text-align: center; padding: 24px; color: var(--muted);">
                      No custom quotation items found matching criteria.
                    </td>
                  </tr>
                  <tr v-for="(itm, idx) in filteredStockItems" :key="itm.name">
                    <td style="text-align: center; font-weight: 700; color: var(--muted);">{{ idx + 1 }}</td>
                    <td style="font-weight: 700; color: var(--navy); font-size: 13.5px;">
                      {{ itm.product_name }}
                    </td>
                    <td style="text-align: center;">
                      <span class="badge badge-purple" style="font-weight: 800; font-size: 11px;">
                        Group #{{ itm.sorting_number }}
                      </span>
                    </td>
                    <td style="text-align: center;">
                      <span class="badge" :class="itm.is_active ? 'badge-green' : 'badge-amber'">
                        {{ itm.is_active ? 'Active' : 'Inactive' }}
                      </span>
                    </td>
                    <td style="text-align: center;">
                      <button type="button" class="btn-action-mini" @click="openStockItemModal(itm)">✏️ Edit</button>
                      <button type="button" class="btn-action-mini red" @click="removeStockItem(itm.name)">🗑️</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <!-- ======================================================== -->
        <!-- MODALS FOR MASTERS CRUD                                  -->
        <!-- ======================================================== -->

        <!-- 1. Container Type Modal -->
        <div v-if="isContainerModalOpen" class="modal-overlay" @click.self="isContainerModalOpen = false">
          <div class="modal-box" style="max-width: 480px; width: 95%;">
            <div class="modal-header">
              <h3 style="margin: 0; font-size: 16px; font-weight: 800; color: var(--navy);">
                {{ editingContainer ? 'Edit Container Type' : 'Add Container Type' }}
              </h3>
              <button type="button" class="close-btn" @click="isContainerModalOpen = false">✕</button>
            </div>
            <div style="padding: 16px;">
              <div class="form-group">
                <label>Container Type Name (e.g. 20 Feet, 40 Feet) *</label>
                <input v-model="containerForm.container_type" type="text" placeholder="e.g. 20 Feet" :disabled="!!editingContainer" />
              </div>
              <div class="form-group">
                <label>Description</label>
                <input v-model="containerForm.description" type="text" placeholder="Standard specifications" />
              </div>
              <div class="form-group" style="display: flex; align-items: center; gap: 8px;">
                <input v-model="containerForm.is_active" type="checkbox" id="ct-active" />
                <label for="ct-active" style="margin: 0; cursor: pointer;">Is Active</label>
              </div>
            </div>
            <div class="modal-footer" style="padding: 12px 16px; display: flex; justify-content: flex-end; gap: 8px;">
              <button type="button" class="btn btn-secondary btn-sm" @click="isContainerModalOpen = false">Cancel</button>
              <button type="button" class="btn btn-primary btn-sm" @click="submitContainerType">Save Container Type</button>
            </div>
          </div>
        </div>

        <!-- 2. Port Modal -->
        <div v-if="isPortModalOpen" class="modal-overlay" @click.self="isPortModalOpen = false">
          <div class="modal-box" style="max-width: 480px; width: 95%;">
            <div class="modal-header">
              <h3 style="margin: 0; font-size: 16px; font-weight: 800; color: var(--navy);">
                {{ editingPort ? 'Edit Port' : 'Add Port' }}
              </h3>
              <button type="button" class="close-btn" @click="isPortModalOpen = false">✕</button>
            </div>
            <div style="padding: 16px;">
              <div class="form-group">
                <label>Port Name (e.g. JNPT, Mundra, Penang) *</label>
                <input v-model="portForm.port_name" type="text" placeholder="Port Name" :disabled="!!editingPort" />
              </div>
              <div class="form-group">
                <label>Country Name *</label>
                <input v-model="portForm.country_name" type="text" placeholder="e.g. India, UAE, Sri Lanka" />
              </div>
              <div class="form-group" style="display: flex; align-items: center; gap: 8px;">
                <input v-model="portForm.is_active" type="checkbox" id="port-active" />
                <label for="port-active" style="margin: 0; cursor: pointer;">Is Active</label>
              </div>
            </div>
            <div class="modal-footer" style="padding: 12px 16px; display: flex; justify-content: flex-end; gap: 8px;">
              <button type="button" class="btn btn-secondary btn-sm" @click="isPortModalOpen = false">Cancel</button>
              <button type="button" class="btn btn-primary btn-sm" @click="submitPort">Save Port</button>
            </div>
          </div>
        </div>

        <!-- 3. Container Expense Modal -->
        <div v-if="isExpenseModalOpen" class="modal-overlay" @click.self="isExpenseModalOpen = false">
          <div class="modal-box" style="max-width: 520px; width: 95%;">
            <div class="modal-header">
              <h3 style="margin: 0; font-size: 16px; font-weight: 800; color: var(--navy);">
                {{ editingExpense ? 'Edit Port Container Expenses' : 'Configure Container Expenses' }}
              </h3>
              <button type="button" class="close-btn" @click="isExpenseModalOpen = false">✕</button>
            </div>
            <div style="padding: 16px;">
              <div class="form-group">
                <label>Port Name *</label>
                <select v-model="expenseForm.port" :disabled="!!editingExpense">
                  <option v-for="p in masters.ports" :key="p.name" :value="p.port_name">{{ p.port_name }} ({{ p.country_name }})</option>
                </select>
              </div>
              <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px;">
                <div class="form-group">
                  <label>20 Feet Exp (₹)</label>
                  <input v-model.number="expenseForm.expense_20_ft" type="number" step="any" />
                </div>
                <div class="form-group">
                  <label>40 Feet Exp (₹)</label>
                  <input v-model.number="expenseForm.expense_40_ft" type="number" step="any" />
                </div>
                <div class="form-group">
                  <label>60 Feet Exp (₹)</label>
                  <input v-model.number="expenseForm.expense_60_ft" type="number" step="any" />
                </div>
              </div>
              <div class="form-group">
                <label>Remarks</label>
                <input v-model="expenseForm.remarks" type="text" placeholder="Handling particulars" />
              </div>
            </div>
            <div class="modal-footer" style="padding: 12px 16px; display: flex; justify-content: flex-end; gap: 8px;">
              <button type="button" class="btn btn-secondary btn-sm" @click="isExpenseModalOpen = false">Cancel</button>
              <button type="button" class="btn btn-primary btn-sm" @click="submitExpense">Save Expenses</button>
            </div>
          </div>
        </div>

        <!-- 4. Port Freight Type Modal -->
        <div v-if="isPftModalOpen" class="modal-overlay" @click.self="isPftModalOpen = false">
          <div class="modal-box" style="max-width: 480px; width: 95%;">
            <div class="modal-header">
              <h3 style="margin: 0; font-size: 16px; font-weight: 800; color: var(--navy);">
                {{ editingPft ? 'Edit Port Freight Type' : 'Add Port Freight Type' }}
              </h3>
              <button type="button" class="close-btn" @click="isPftModalOpen = false">✕</button>
            </div>
            <div style="padding: 16px;">
              <div class="form-group">
                <label>Port Freight Name (e.g. 20 JNPT, 40 MUNDRA) *</label>
                <input v-model="pftForm.port_freight_name" type="text" placeholder="e.g. 20 JNPT" :disabled="!!editingPft" />
              </div>
              <div class="form-group" style="display: flex; align-items: center; gap: 8px;">
                <input v-model="pftForm.is_active" type="checkbox" id="pft-active" />
                <label for="pft-active" style="margin: 0; cursor: pointer;">Is Active</label>
              </div>
            </div>
            <div class="modal-footer" style="padding: 12px 16px; display: flex; justify-content: flex-end; gap: 8px;">
              <button type="button" class="btn btn-secondary btn-sm" @click="isPftModalOpen = false">Cancel</button>
              <button type="button" class="btn btn-primary btn-sm" @click="submitPft">Save Freight Type</button>
            </div>
          </div>
        </div>

        <!-- 5. Port Wise Freight Modal -->
        <div v-if="isPwfModalOpen" class="modal-overlay" @click.self="isPwfModalOpen = false">
          <div class="modal-box" style="max-width: 600px; width: 95%;">
            <div class="modal-header">
              <h3 style="margin: 0; font-size: 16px; font-weight: 800; color: var(--navy);">
                Configure Port Wise Freight
              </h3>
              <button type="button" class="close-btn" @click="isPwfModalOpen = false">✕</button>
            </div>
            <div style="padding: 16px;">
              <div class="form-group">
                <label>Destination Port *</label>
                <select v-model="pwfForm.port">
                  <option v-for="p in masters.ports" :key="p.name" :value="p.port_name">{{ p.port_name }} ({{ p.country_name }})</option>
                </select>
              </div>

              <div style="margin-top: 14px;">
                <div style="font-size: 13px; font-weight: 700; color: var(--navy); margin-bottom: 8px;">
                  Freight Rates Matrix ($ / ₹)
                </div>
                <div v-for="pft in masters.port_freight_types" :key="pft.port_freight_name" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; padding: 6px 10px; background: var(--panel-soft); border-radius: 4px;">
                  <span style="font-weight: 700; font-family: var(--font-mono); font-size: 13px;">{{ pft.port_freight_name }}</span>
                  <input
                    v-model.number="pwfRatesMap[pft.port_freight_name]"
                    type="number"
                    step="any"
                    placeholder="0.00"
                    style="width: 130px; text-align: right; font-weight: 700;"
                  />
                </div>
              </div>
            </div>
            <div class="modal-footer" style="padding: 12px 16px; display: flex; justify-content: flex-end; gap: 8px;">
              <button type="button" class="btn btn-secondary btn-sm" @click="isPwfModalOpen = false">Cancel</button>
              <button type="button" class="btn btn-primary btn-sm" @click="submitPwf">Save Port Freight Rates</button>
            </div>
          </div>
        </div>

        <!-- 6. Stock Item Modal (Custom Quotation Item) -->
        <div v-if="isStockItemModalOpen" class="modal-overlay" @click.self="isStockItemModalOpen = false">
          <div class="modal-box" style="max-width: 500px; width: 95%;">
            <div class="modal-header">
              <h3 style="margin: 0; font-size: 16px; font-weight: 800; color: var(--navy);">
                {{ editingStockItem ? 'Edit Quotation Custom Item' : 'Add Quotation Custom Item' }}
              </h3>
              <button type="button" class="close-btn" @click="isStockItemModalOpen = false">✕</button>
            </div>
            <div style="padding: 16px;">
              <div style="background: rgba(47, 111, 214, 0.08); padding: 8px 12px; border-radius: 6px; margin-bottom: 14px; font-size: 11.5px; color: var(--navy);">
                💡 <strong>Notice:</strong> This item is isolated from Brokerage inventory &amp; general ledgers.
              </div>
              <div class="form-group">
                <label>Product Name (e.g. Moong Dal SMALL, Toor Dal Indian) *</label>
                <input v-model="stockItemForm.product_name" type="text" placeholder="Commodity Item Name" :disabled="!!editingStockItem" />
              </div>
              <div class="form-group">
                <label>Sorting Number (1: Moong, 2: Toor, 3: Urid/Chana, 4: Masoor, 5: Gram, 6: Chick Peas, 7: Sesame) *</label>
                <input v-model.number="stockItemForm.sorting_number" type="number" min="1" max="99" />
              </div>
              <div class="form-group">
                <label>Notes / Specification Details</label>
                <input v-model="stockItemForm.notes" type="text" placeholder="e.g. Sortex Clean 99.95% / Imported" />
              </div>
              <div class="form-group" style="display: flex; align-items: center; gap: 8px;">
                <input v-model="stockItemForm.is_active" type="checkbox" id="item-active" />
                <label for="item-active" style="margin: 0; cursor: pointer;">Is Active</label>
              </div>
            </div>
            <div class="modal-footer" style="padding: 12px 16px; display: flex; justify-content: flex-end; gap: 8px;">
              <button type="button" class="btn btn-secondary btn-sm" @click="isStockItemModalOpen = false">Cancel</button>
              <button type="button" class="btn btn-primary btn-sm" @click="submitStockItem">Save Product Item</button>
            </div>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useFrappeApi } from '../composables/useFrappeApi'
import { showToast } from '../composables/useKeyboardEngine'

const router = useRouter()
const route = useRoute()
const {
  getQuotationMasters,
  saveQuotationContainerType,
  deleteQuotationContainerType,
  saveQuotationPort,
  deleteQuotationPort,
  saveQuotationContainerExpense,
  deleteQuotationContainerExpense,
  saveQuotationPortFreightType,
  deleteQuotationPortFreightType,
  saveQuotationPortWiseFreight,
  deleteQuotationPortWiseFreight,
  saveQuotationStockItem,
  deleteQuotationStockItem,
} = useFrappeApi()

const validTabs = [
  'overview',
  'container_type',
  'port_master',
  'container_expenses',
  'port_freight_type',
  'port_wise_freight',
  'stock_master',
]
const initialTab = validTabs.includes(route.query.tab) ? route.query.tab : 'overview'
const currentTab = ref(initialTab)

watch(
  () => route.query.tab,
  (newTab) => {
    if (newTab && validTabs.includes(newTab)) {
      currentTab.value = newTab
    }
  }
)
const loading = ref(false)

const masters = reactive({
  container_types: [],
  ports: [],
  container_expenses: [],
  port_freight_types: [],
  port_wise_freights: [],
  stock_items: [],
})

// Search & Sorting filter for Stock Items
const stockItemSearch = ref('')
const selectedSortFilter = ref('all')

const sortingGroups = [
  { id: '1', label: 'Group 1: Moong' },
  { id: '2', label: 'Group 2: Toor' },
  { id: '3', label: 'Group 3: Urid / Chana' },
  { id: '4', label: 'Group 4: Masoor / Moth' },
  { id: '5', label: 'Group 5: Gram' },
  { id: '6', label: 'Group 6: Chick Peas' },
  { id: '7', label: 'Group 7: Sesame' },
]

const filteredStockItems = computed(() => {
  let list = masters.stock_items || []
  if (selectedSortFilter.value !== 'all') {
    list = list.filter((itm) => String(itm.sorting_number) === String(selectedSortFilter.value))
  }
  if (stockItemSearch.value.trim()) {
    const q = stockItemSearch.value.toLowerCase().trim()
    list = list.filter((itm) => itm.product_name.toLowerCase().includes(q))
  }
  return list
})

const loadAllMasters = async () => {
  loading.value = true
  try {
    const res = await getQuotationMasters()
    masters.container_types = res.container_types || []
    masters.ports = res.ports || []
    masters.container_expenses = res.container_expenses || []
    masters.port_freight_types = res.port_freight_types || []
    masters.port_wise_freights = res.port_wise_freights || []
    masters.stock_items = res.stock_items || []
  } catch (err) {
    console.error('Failed to load quotation masters:', err)
    showToast('Failed to load quotation masters: ' + (err?.message || err), 'error')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadAllMasters()
})

// -------------------------------------------------------------
// Container Types CRUD
// -------------------------------------------------------------
const isContainerModalOpen = ref(false)
const editingContainer = ref(null)
const containerForm = reactive({ container_type: '', description: '', is_active: 1 })

const openContainerModal = (item = null) => {
  editingContainer.value = item
  if (item) {
    containerForm.container_type = item.container_type
    containerForm.description = item.description || ''
    containerForm.is_active = item.is_active ? 1 : 0
  } else {
    containerForm.container_type = ''
    containerForm.description = ''
    containerForm.is_active = 1
  }
  isContainerModalOpen.value = true
}

const submitContainerType = async () => {
  if (!containerForm.container_type.trim()) {
    showToast('Container Type is required', 'error')
    return
  }
  try {
    await saveQuotationContainerType({
      name: editingContainer.value?.name,
      container_type: containerForm.container_type.trim(),
      description: containerForm.description,
      is_active: containerForm.is_active,
    })
    showToast('Container type saved successfully', 'success')
    isContainerModalOpen.value = false
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to save container type: ' + (e?.message || e), 'error')
  }
}

const removeContainerType = async (name) => {
  if (!confirm(`Delete container type ${name}?`)) return
  try {
    await deleteQuotationContainerType(name)
    showToast('Deleted', 'success')
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to delete: ' + (e?.message || e), 'error')
  }
}

// -------------------------------------------------------------
// Ports CRUD
// -------------------------------------------------------------
const isPortModalOpen = ref(false)
const editingPort = ref(null)
const portForm = reactive({ port_name: '', country_name: 'India', is_active: 1 })

const openPortModal = (item = null) => {
  editingPort.value = item
  if (item) {
    portForm.port_name = item.port_name
    portForm.country_name = item.country_name || 'India'
    portForm.is_active = item.is_active ? 1 : 0
  } else {
    portForm.port_name = ''
    portForm.country_name = 'India'
    portForm.is_active = 1
  }
  isPortModalOpen.value = true
}

const submitPort = async () => {
  if (!portForm.port_name.trim()) {
    showToast('Port Name is required', 'error')
    return
  }
  try {
    await saveQuotationPort({
      name: editingPort.value?.name,
      port_name: portForm.port_name.trim(),
      country_name: portForm.country_name.trim(),
      is_active: portForm.is_active,
    })
    showToast('Port saved successfully', 'success')
    isPortModalOpen.value = false
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to save port: ' + (e?.message || e), 'error')
  }
}

const removePort = async (name) => {
  if (!confirm(`Delete port ${name}?`)) return
  try {
    await deleteQuotationPort(name)
    showToast('Port deleted', 'success')
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to delete: ' + (e?.message || e), 'error')
  }
}

// -------------------------------------------------------------
// Container Expenses CRUD
// -------------------------------------------------------------
const isExpenseModalOpen = ref(false)
const editingExpense = ref(null)
const expenseForm = reactive({ port: '', expense_20_ft: 0, expense_40_ft: 0, expense_60_ft: 0, remarks: '' })

const openExpenseModal = (item = null) => {
  editingExpense.value = item
  if (item) {
    expenseForm.port = item.port
    expenseForm.expense_20_ft = item.expense_20_ft || 0
    expenseForm.expense_40_ft = item.expense_40_ft || 0
    expenseForm.expense_60_ft = item.expense_60_ft || 0
    expenseForm.remarks = item.remarks || ''
  } else {
    expenseForm.port = masters.ports[0]?.port_name || ''
    expenseForm.expense_20_ft = 0
    expenseForm.expense_40_ft = 0
    expenseForm.expense_60_ft = 0
    expenseForm.remarks = ''
  }
  isExpenseModalOpen.value = true
}

const submitExpense = async () => {
  if (!expenseForm.port) {
    showToast('Port is required', 'error')
    return
  }
  try {
    await saveQuotationContainerExpense({
      port: expenseForm.port,
      expense_20_ft: expenseForm.expense_20_ft,
      expense_40_ft: expenseForm.expense_40_ft,
      expense_60_ft: expenseForm.expense_60_ft,
      remarks: expenseForm.remarks,
    })
    showToast('Container expenses saved', 'success')
    isExpenseModalOpen.value = false
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to save expenses: ' + (e?.message || e), 'error')
  }
}

const removeExpense = async (name) => {
  if (!confirm(`Delete expenses for ${name}?`)) return
  try {
    await deleteQuotationContainerExpense(name)
    showToast('Deleted', 'success')
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to delete: ' + (e?.message || e), 'error')
  }
}

// -------------------------------------------------------------
// Port Freight Types CRUD
// -------------------------------------------------------------
const isPftModalOpen = ref(false)
const editingPft = ref(null)
const pftForm = reactive({ port_freight_name: '', is_active: 1 })

const openPftModal = (item = null) => {
  editingPft.value = item
  if (item) {
    pftForm.port_freight_name = item.port_freight_name
    pftForm.is_active = item.is_active ? 1 : 0
  } else {
    pftForm.port_freight_name = ''
    pftForm.is_active = 1
  }
  isPftModalOpen.value = true
}

const submitPft = async () => {
  if (!pftForm.port_freight_name.trim()) {
    showToast('Port Freight Name is required', 'error')
    return
  }
  try {
    await saveQuotationPortFreightType({
      name: editingPft.value?.name,
      port_freight_name: pftForm.port_freight_name.trim(),
      is_active: pftForm.is_active,
    })
    showToast('Port freight type saved', 'success')
    isPftModalOpen.value = false
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to save: ' + (e?.message || e), 'error')
  }
}

const removePft = async (name) => {
  if (!confirm(`Delete freight type ${name}?`)) return
  try {
    await deleteQuotationPortFreightType(name)
    showToast('Deleted', 'success')
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to delete: ' + (e?.message || e), 'error')
  }
}

// -------------------------------------------------------------
// Port Wise Freight CRUD & Detail Matrix
// -------------------------------------------------------------
const isPwfModalOpen = ref(false)
const pwfForm = reactive({ port: '' })
const pwfRatesMap = reactive({})
const activePwfMatrix = ref(null)

const openPwfModal = () => {
  pwfForm.port = masters.ports[0]?.port_name || ''
  masters.port_freight_types.forEach((pft) => {
    pwfRatesMap[pft.port_freight_name] = 0
  })
  isPwfModalOpen.value = true
}

const openPwfMatrixDetail = (pwf) => {
  // Clone object to avoid mutating directly
  activePwfMatrix.value = JSON.parse(JSON.stringify(pwf))
}

const savePwfMatrixRates = async () => {
  if (!activePwfMatrix.value) return
  try {
    await saveQuotationPortWiseFreight({
      port: activePwfMatrix.value.port,
      country: activePwfMatrix.value.country,
      has_log: activePwfMatrix.value.has_log ? 1 : 0,
      rates: activePwfMatrix.value.rates || [],
    })
    showToast('Freight matrix rates updated successfully', 'success')
    activePwfMatrix.value = null
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to save matrix rates: ' + (e?.message || e), 'error')
  }
}

const submitPwf = async () => {
  if (!pwfForm.port) {
    showToast('Port is required', 'error')
    return
  }
  const ratesList = Object.keys(pwfRatesMap).map((k) => ({
    freight_type: k,
    freight: Number(pwfRatesMap[k]) || 0,
  }))

  try {
    await saveQuotationPortWiseFreight({
      port: pwfForm.port,
      has_log: 1,
      rates: ratesList,
    })
    showToast('Port wise freight rates saved', 'success')
    isPwfModalOpen.value = false
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to save port wise freight: ' + (e?.message || e), 'error')
  }
}

const removePwf = async (name) => {
  if (!confirm(`Delete freight configuration for ${name}?`)) return
  try {
    await deleteQuotationPortWiseFreight(name)
    showToast('Deleted', 'success')
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to delete: ' + (e?.message || e), 'error')
  }
}

// -------------------------------------------------------------
// Stock Items (Custom Quotation Items) CRUD
// -------------------------------------------------------------
const isStockItemModalOpen = ref(false)
const editingStockItem = ref(null)
const stockItemForm = reactive({ product_name: '', sorting_number: 1, notes: '', is_active: 1 })

const openStockItemModal = (item = null) => {
  editingStockItem.value = item
  if (item) {
    stockItemForm.product_name = item.product_name
    stockItemForm.sorting_number = item.sorting_number || 1
    stockItemForm.notes = item.notes || ''
    stockItemForm.is_active = item.is_active ? 1 : 0
  } else {
    stockItemForm.product_name = ''
    stockItemForm.sorting_number = 1
    stockItemForm.notes = ''
    stockItemForm.is_active = 1
  }
  isStockItemModalOpen.value = true
}

const submitStockItem = async () => {
  if (!stockItemForm.product_name.trim()) {
    showToast('Product Name is required', 'error')
    return
  }
  try {
    await saveQuotationStockItem({
      name: editingStockItem.value?.name,
      product_name: stockItemForm.product_name.trim(),
      sorting_number: stockItemForm.sorting_number,
      notes: stockItemForm.notes,
      is_active: stockItemForm.is_active,
    })
    showToast('Quotation product item saved', 'success')
    isStockItemModalOpen.value = false
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to save item: ' + (e?.message || e), 'error')
  }
}

const removeStockItem = async (name) => {
  if (!confirm(`Delete custom quotation product ${name}?`)) return
  try {
    await deleteQuotationStockItem(name)
    showToast('Deleted', 'success')
    await loadAllMasters()
  } catch (e) {
    showToast('Failed to delete: ' + (e?.message || e), 'error')
  }
}

const formatCurrency = (val) => {
  const num = Number(val) || 0
  return '₹' + num.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}
</script>

<style scoped>
.quotation-header-card {
  background: linear-gradient(135deg, #0b1d38 0%, #132b4e 100%);
  border-radius: 10px;
  padding: 18px 22px;
  color: #fff;
  margin-bottom: 16px;
  box-shadow: var(--shadow-md);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.module-avatar-icon {
  background: rgba(255, 255, 255, 0.15);
  width: 46px;
  height: 46px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.module-switcher-box {
  display: flex;
  align-items: center;
  gap: 6px;
  background: rgba(0, 0, 0, 0.25);
  padding: 4px 6px;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.15);
}

.switcher-label {
  font-size: 10px;
  font-weight: 800;
  color: #94a3b8;
  letter-spacing: 0.5px;
  margin-right: 4px;
  margin-left: 4px;
}

.switcher-btn {
  padding: 5px 12px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 700;
  text-decoration: none;
  color: #cbd5e1;
  transition: all 0.2s ease;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.switcher-btn:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.1);
}

.switcher-btn.active {
  background: #2563eb;
  color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.isolation-notice-banner {
  margin-top: 14px;
  padding: 10px 14px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 6px;
  border-left: 4px solid var(--amber);
}

.quotation-nav-tabs {
  display: flex;
  gap: 6px;
  overflow-x: auto;
  border-bottom: 2px solid var(--line);
  padding-bottom: 6px;
  margin-bottom: 18px;
}

.q-tab-btn {
  background: var(--panel);
  border: 1px solid var(--line);
  color: var(--text);
  font-size: 12px;
  font-weight: 700;
  padding: 8px 14px;
  border-radius: 6px;
  cursor: pointer;
  white-space: nowrap;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  transition: all 0.15s ease;
}

.q-tab-btn:hover {
  background: var(--panel-soft);
  border-color: var(--blue);
}

.q-tab-btn.active {
  background: var(--navy);
  color: #fff;
  border-color: var(--navy);
}

.q-tab-btn .count-pill {
  background: rgba(0, 0, 0, 0.1);
  padding: 1px 6px;
  border-radius: 10px;
  font-size: 10.5px;
}

.q-tab-btn.active .count-pill {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
}

.overview-group-card {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 8px;
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.overview-group-header {
  padding: 12px 18px;
  background: var(--panel-soft);
  border-bottom: 1px solid var(--line);
  display: flex;
  align-items: center;
  gap: 10px;
}

.menu-items-list {
  padding: 8px 12px;
}

.menu-row-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.15s ease;
  margin-bottom: 4px;
}

.menu-row-item:hover {
  background: var(--panel-soft);
  transform: translateX(3px);
}

.menu-row-item.highlight {
  background: rgba(47, 111, 214, 0.04);
  border: 1px dashed rgba(47, 111, 214, 0.3);
}

.row-badge {
  background: var(--navy);
  color: #fff;
  width: 22px;
  height: 22px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 800;
}

.row-badge.gold {
  background: var(--amber);
}

.row-title {
  font-weight: 800;
  font-size: 13.5px;
  color: var(--navy);
}

.row-sub {
  font-size: 11px;
  color: var(--muted);
}

.master-pane-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--line);
}

.master-pane-title {
  font-size: 16px;
  font-weight: 800;
  color: var(--navy);
  margin: 0;
}

.master-pane-sub {
  font-size: 12px;
  color: var(--muted);
  margin-top: 2px;
}

.master-table-wrapper {
  background: var(--panel);
  border: 1px solid var(--line);
  border-radius: 8px;
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.btn-action-mini {
  background: var(--panel-soft);
  border: 1px solid var(--line);
  padding: 3px 8px;
  font-size: 11px;
  font-weight: 700;
  border-radius: 4px;
  cursor: pointer;
  margin: 0 2px;
  transition: all 0.15s ease;
}

.btn-action-mini:hover {
  background: var(--line);
}

.btn-action-mini.red {
  color: var(--red);
}

.btn-action-mini.red:hover {
  background: var(--red-soft);
  border-color: var(--red);
}

.sorting-pills-row {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

.sort-pill {
  background: var(--panel);
  border: 1px solid var(--line);
  font-size: 11px;
  font-weight: 700;
  padding: 4px 8px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.15s ease;
}

.sort-pill:hover {
  background: var(--panel-soft);
}

.sort-pill.active {
  background: var(--navy);
  color: #fff;
  border-color: var(--navy);
}

.close-btn {
  background: none;
  border: none;
  font-size: 16px;
  font-weight: 800;
  cursor: pointer;
  color: var(--muted);
}

.close-btn:hover {
  color: var(--text);
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>

