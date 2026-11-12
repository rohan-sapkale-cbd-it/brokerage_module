<template>
  <header class="top-nav">
    <div style="display: flex; align-items: center; gap: 16px; flex-wrap: wrap;">
      <router-link to="/" class="brand">
        <div class="brand-icon">💼</div>
        <div>
          <div class="brand-title">Brokerage &amp; Quotation Desk</div>
          <div class="brand-subtitle">Enterprise Commodity Brokerage &amp; Port Quotations</div>
        </div>
      </router-link>

      <!-- Primary Gateway Module Switcher -->
      <div class="nav-module-pills">
        <router-link to="/" class="module-pill" :class="{ active: !isQuotationRoute }">
          <span>💼 Broker Module</span>
        </router-link>
        <router-link to="/quotation" class="module-pill quotation-pill" :class="{ active: isQuotationRoute }">
          <span>🚢 Quotation Module</span>
        </router-link>
      </div>

      <!-- Navigation Links for Active Module -->
      <nav v-if="!isQuotationRoute" class="nav-links">
        <router-link to="/" class="nav-item" active-class="active" exact>
          <span>📊</span>
          <span>Dashboard</span>
        </router-link>

        <router-link to="/purchase" class="nav-item" active-class="active">
          <span>🛒</span>
          <span>Purchase Entry</span>
          <kbd>F9</kbd>
        </router-link>

        <router-link to="/sell" class="nav-item" active-class="active">
          <span>🏷️</span>
          <span>Sell Entry</span>
          <kbd>F8</kbd>
        </router-link>

        <router-link to="/brokers" class="nav-item" active-class="active">
          <span>👥</span>
          <span>Brokers Setup</span>
        </router-link>

        <router-link to="/rate-configs" class="nav-item" active-class="active">
          <span>📅</span>
          <span>Date-Wise Rates</span>
        </router-link>

        <router-link to="/registers" class="nav-item" active-class="active">
          <span>📋</span>
          <span>Registers</span>
        </router-link>
      </nav>

      <!-- Navigation Links when inside Quotation Module -->
      <nav v-else class="nav-links">
        <router-link to="/quotation" class="nav-item" active-class="active">
          <span>🏢</span>
          <span>Quotation Masters</span>
        </router-link>
        <router-link to="/" class="nav-item" style="color: #94a3b8;">
          <span>← Back to Brokerage</span>
        </router-link>
      </nav>
    </div>

    <div style="display: flex; align-items: center; gap: 14px;">
      <div class="user-badge">
        <span style="font-size: 11px; background: rgba(255,255,255,0.12); padding: 3px 8px; border-radius: 4px;">
          🏢 {{ bootState.defaultCompany || 'ERPNext' }}
        </span>
        <span style="font-weight: 600;">{{ bootState.fullName || bootState.user }}</span>
      </div>

      <a
        href="/app/brokerage-module"
        class="btn btn-secondary btn-sm"
        style="background: rgba(255,255,255,0.1); border-color: rgba(255,255,255,0.2); color: #fff;"
        title="Open Brokerage Module Workspace in ERPNext Desk"
      >
        <span>🏛️ Workspace</span>
      </a>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { bootState } from '../composables/useFrappeApi'

const route = useRoute()
const isQuotationRoute = computed(() => route.path.startsWith('/quotation'))
</script>

<style scoped>
.nav-module-pills {
  display: inline-flex;
  background: rgba(0, 0, 0, 0.3);
  padding: 3px;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.15);
  gap: 3px;
}

.module-pill {
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 11.5px;
  font-weight: 700;
  color: #cbd5e1;
  text-decoration: none;
  transition: all 0.15s ease;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.module-pill:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.1);
}

.module-pill.active {
  background: #2563eb;
  color: #fff;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
}

.module-pill.quotation-pill.active {
  background: #d97706;
  color: #fff;
}
</style>

