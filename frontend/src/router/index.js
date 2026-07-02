import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import POS from '../views/Pos.vue'
import Inventory from '../views/Inventory.vue'
import Customers from '../views/Customers.vue'
import Analytics from '../views/Analytics.vue'
import Login from '../views/Login.vue'
const routes = [
  { path: '/login', component: Login, meta: { public: true } },
  { path: '/', component: Dashboard },
  { path: '/pos', component: POS },
  { path: '/inventory', component: Inventory },
  { path: '/customers', component: Customers },
  { path: '/analytics', component: Analytics },
]
const router = createRouter({ history: createWebHistory(), routes })
router.beforeEach((to) => { if (!to.meta.public && !localStorage.getItem('token')) return '/login' })
export default router
