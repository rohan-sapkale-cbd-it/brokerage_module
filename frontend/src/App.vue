<template>
  <div id="app">
    <TopBar />
    <NavigationPillars />
    <RouterView :key="$route.fullPath" />
    <FunctionKeyBar />

    <!-- Modals & Overlays -->
    <ConfirmModal />
    <DateModal />
    <HelpModal />
    <Toast />
    <BrokerModal
      :show="globalUiState.isBrokerModalOpen.value"
      @close="globalUiState.isBrokerModalOpen.value = false"
      @saved="onBrokerSaved"
    />
    <RateConfigModal
      :show="globalUiState.isRateModalOpen.value"
      @close="globalUiState.isRateModalOpen.value = false"
      @saved="onRateSaved"
    />
    <ItemModal
      :show="globalUiState.isItemModalOpen.value"
      :item-data="globalUiState.itemModalData.value"
      @close="closeGlobalItemModal"
      @saved="onItemSaved"
    />
    <StockGroupModal
      :show="globalUiState.isStockGroupModalOpen.value"
      :group-data="globalUiState.stockGroupModalData.value"
      @close="closeGlobalStockGroupModal"
      @saved="onStockGroupSaved"
    />
    <DollarConverterModal
      :show="isConverterOpen || globalUiState.isDollarModalOpen.value"
      @close="onDollarModalClose"
    />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import TopBar from './components/common/TopBar.vue'
import NavigationPillars from './components/common/NavigationPillars.vue'
import FunctionKeyBar from './components/common/FunctionKeyBar.vue'
import ConfirmModal from './components/common/ConfirmModal.vue'
import DateModal from './components/common/DateModal.vue'
import HelpModal from './components/common/HelpModal.vue'
import Toast from './components/common/Toast.vue'
import BrokerModal from './components/BrokerModal.vue'
import RateConfigModal from './components/RateConfigModal.vue'
import ItemModal from './components/ItemModal.vue'
import StockGroupModal from './components/StockGroupModal.vue'
import DollarConverterModal from './components/DollarConverterModal.vue'
import { useFrappeApi } from './composables/useFrappeApi'
import { useTheme } from './composables/useTheme'
import { useDollarRate, isConverterOpen, closeDollarConverter } from './composables/useDollarRate'
import {
  globalUiState,
  showToast,
  closeGlobalItemModal,
  closeGlobalStockGroupModal
} from './composables/useKeyboardEngine'

const { boot } = useFrappeApi()
const { initTheme } = useTheme()
const { initDollarRate } = useDollarRate()

const onDollarModalClose = () => {
  closeDollarConverter()
  globalUiState.isDollarModalOpen.value = false
}

const onBrokerSaved = () => {
  globalUiState.isBrokerModalOpen.value = false
  showToast('Broker master saved successfully!')
  window.dispatchEvent(new CustomEvent('broker-master-updated'))
}

const onRateSaved = () => {
  globalUiState.isRateModalOpen.value = false
  showToast('Rate configuration saved successfully!')
  window.dispatchEvent(new CustomEvent('rate-config-updated'))
}

const onItemSaved = () => {
  closeGlobalItemModal()
  showToast('Commodity / Item master saved successfully!')
  window.dispatchEvent(new CustomEvent('item-master-updated'))
}

const onStockGroupSaved = () => {
  closeGlobalStockGroupModal()
  showToast('Stock group saved successfully!')
  window.dispatchEvent(new CustomEvent('stock-group-updated'))
}

onMounted(async () => {
  initTheme()
  await boot()
  await initDollarRate()
})
</script>
