// Определяем базовый URL автоматически
// Если фронтенд и бэкенд на одном домене (production build) — используем относительный путь
// Если фронтенд на localhost:5173, а бэкенд на 8000 — используем полный URL
const isDev = import.meta.env.DEV
const BASE = isDev ? (import.meta.env.VITE_API_URL || 'http://localhost:8000') : ''

// Fallback storage для Safari private mode и кросс-доменных запросов
function safeStorage() {
  try {
    const test = '__test__'
    localStorage.setItem(test, test)
    localStorage.removeItem(test)
    return localStorage
  } catch (e) {
    const memory = {}
    return {
      getItem: (k) => memory[k] || null,
      setItem: (k, v) => memory[k] = v,
      removeItem: (k) => delete memory[k],
      clear: () => Object.keys(memory).forEach(k => delete memory[k]),
    }
  }
}

const storage = safeStorage()

async function req(method, path, body = null) {
  const token = storage.getItem('token')
  const url = `${BASE}${path}`
  
  const options = {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    credentials: isDev ? 'omit' : 'same-origin',
  }
  
  if (body) {
    options.body = JSON.stringify(body)
  }
  
  try {
    const res = await fetch(url, options)
    
    if (!res.ok) {
      let err = {}
      try {
        err = await res.json()
      } catch {
        err = { detail: `HTTP ${res.status}: ${res.statusText}` }
      }
      throw err
    }
    
    return res.json()
  } catch (e) {
    if (e.detail) throw e
    throw { detail: 'Ошибка соединения с сервером' }
  }
}

export const api = {
  login: (u, p) => req('POST', '/api/auth/login', { username: u, password: p }),
  createSale: (data) => req('POST', '/api/sales/', data),
  listSales: (skip = 0) => req('GET', `/api/sales/?skip=${skip}&limit=50`),
  todayStats: () => req('GET', '/api/sales/today'),
  weeklyStats: () => req('GET', '/api/sales/weekly'),
  listProducts: (search = '', cat = '') => req('GET', `/api/inventory/?search=${search}&category=${cat}`),
  createProduct: (d) => req('POST', '/api/inventory/', d),
  updateProduct: (id, d) => req('PUT', `/api/inventory/${id}`, d),
  deleteProduct: (id) => req('DELETE', `/api/inventory/${id}`),
  stockAlerts: () => req('GET', '/api/inventory/alerts'),
  inventorySummary: () => req('GET', '/api/inventory/summary'),
  getByBarcode: (bc) => req('GET', `/api/inventory/barcode/${bc}`),
  restock: (id, qty) => req('POST', `/api/inventory/${id}/restock?qty=${qty}`),
  listCustomers: (search = '') => req('GET', `/api/customers/?search=${search}`),
  createCustomer: (d) => req('POST', '/api/customers/', d),
  getCustomer: (id) => req('GET', `/api/customers/${id}`),
  updateCustomer: (id, d) => req('PUT', `/api/customers/${id}`, d),
  tierStats: () => req('GET', '/api/customers/stats/tiers'),
  summary: (period = 'month') => req('GET', `/api/reports/summary?period=${period}`),
  topProducts: (period = 'month') => req('GET', `/api/reports/top-products?period=${period}`),
  paymentMethods: () => req('GET', '/api/reports/payment-methods'),
  aiInsights: () => req('GET', '/api/ai/insights'),
  aiChat: (q) => req('GET', `/api/ai/chat?q=${encodeURIComponent(q)}`),
}

// Утилиты для работы с токеном
export const auth = {
  setToken: (token, name, role) => {
    storage.setItem('token', token)
    storage.setItem('userName', name)
    storage.setItem('role', role)
  },
  clear: () => storage.clear(),
  getUser: () => ({
    name: storage.getItem('userName'),
    role: storage.getItem('role'),
  }),
}