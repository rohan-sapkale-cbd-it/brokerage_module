import { createRouter, createWebHashHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import PurchaseEntryView from '../views/PurchaseEntryView.vue'
import SalesEntryView from '../views/SalesEntryView.vue'
import PaymentEntryView from '../views/PaymentEntryView.vue'
import ReceiptEntryView from '../views/ReceiptEntryView.vue'
import BrokersView from '../views/BrokersView.vue'
import RateConfigsView from '../views/RateConfigsView.vue'
import RegistersView from '../views/RegistersView.vue'
import ItemsView from '../views/ItemsView.vue'
import QuotationMastersView from '../views/QuotationMastersView.vue'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: DashboardView,
    meta: { title: 'Dashboard — Brokerage Desk' },
  },
  {
    path: '/quotation',
    name: 'QuotationMasters',
    component: QuotationMastersView,
    meta: { title: 'Quotation Module Masters — Brokerage & Quotation Desk' },
  },
  {
    path: '/quotation-masters',
    redirect: '/quotation',
  },
  {
    path: '/purchase',
    name: 'PurchaseEntry',
    component: PurchaseEntryView,
    meta: { title: 'Purchase Entry — Brokerage Desk' },
  },
  {
    path: '/sell',
    name: 'SalesEntry',
    component: SalesEntryView,
    meta: { title: 'Sell Entry — Brokerage Desk' },
  },
  {
    path: '/payment',
    name: 'PaymentEntry',
    component: PaymentEntryView,
    meta: { title: 'Payment Entry — Brokerage Desk' },
  },
  {
    path: '/receipt',
    name: 'ReceiptEntry',
    component: ReceiptEntryView,
    meta: { title: 'Receipt Entry — Brokerage Desk' },
  },
  {
    path: '/items',
    name: 'Items',
    component: ItemsView,
    meta: { title: 'Commodity Masters & Stock Groups — Brokerage Desk' },
  },
  {
    path: '/brokers',
    name: 'Brokers',
    component: BrokersView,
    meta: { title: 'Brokers Directory — Brokerage Desk' },
  },
  {
    path: '/rate-configs',
    name: 'RateConfigs',
    component: RateConfigsView,
    meta: { title: 'Date-Wise Rate Configurations — Brokerage Desk' },
  },
  {
    path: '/registers',
    name: 'Registers',
    component: RegistersView,
    meta: { title: 'Registers — Brokerage Desk' },
  },
  {
    path: '/payment-register',
    name: 'PaymentRegister',
    component: RegistersView,
    props: { type: 'Payment' },
    meta: { title: 'Payment Register — Brokerage Desk' },
  },
  {
    path: '/receipt-register',
    name: 'ReceiptRegister',
    component: RegistersView,
    props: { type: 'Receipt' },
    meta: { title: 'Receipt Register — Brokerage Desk' },
  },
  {
    path: '/sales-outstanding',
    name: 'SalesOutstanding',
    component: RegistersView,
    props: { type: 'SalesOutstanding' },
    meta: { title: 'Sales Outstanding Register — Brokerage Desk' },
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/',
  },
]

export const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

