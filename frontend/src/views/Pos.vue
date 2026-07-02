<template>
  <div>
    <div class="page-title">Касса</div>
    <div style="display:flex;gap:8px;margin-bottom:16px">
      <input class="form-control" v-model="search" placeholder="Поиск товара..." @keyup.enter="scanBarcode" />
      <button class="btn btn-primary" @click="scanBarcode" style="flex-shrink:0">Найти</button>
    </div>
    <div class="card" style="padding:0;margin-bottom:16px">
      <div class="table-wrap">
        <table>
          <thead><tr><th>Товар</th><th>Цена</th><th></th></tr></thead>
          <tbody>
            <tr v-for="p in filtered" :key="p.id" @click="addItem(p)" style="cursor:pointer">
              <td><div style="font-weight:500">{{ p.name }}</div><div style="font-size:11px;color:var(--text-muted)">{{ p.barcode }}</div></td>
              <td style="font-weight:600">{{ fmt(p.sell_price) }}</td>
              <td><button class="btn btn-primary btn-sm" @click.stop="addItem(p)">+</button></td>
            </tr>
          </tbody>
        </table>
        <div class="mobile-list">
          <div v-for="p in filtered" :key="p.id" class="list-item" @click="addItem(p)">
            <div class="list-item-content">
              <div class="list-item-title">{{ p.name }}</div>
              <div class="list-item-subtitle">{{ p.barcode }} · {{ p.stock }} шт</div>
            </div>
            <div class="list-item-right">
              <div class="list-item-price">{{ fmt(p.sell_price) }}</div>
              <button class="btn btn-primary btn-sm" @click.stop="addItem(p)" style="margin-top:4px">+</button>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div class="card" v-if="cart.length > 0">
      <div style="font-size:15px;font-weight:600;margin-bottom:12px">Корзина ({{ cartCount }})</div>
      <div v-for="item in cart" :key="item.id" style="display:flex;align-items:center;gap:10px;padding:10px 0;border-bottom:1px solid var(--border)">
        <div style="flex:1">
          <div style="font-weight:500">{{ item.name }}</div>
          <div style="font-size:12px;color:var(--text-muted)">{{ fmt(item.sell_price) }} x {{ item.qty }}</div>
        </div>
        <div style="display:flex;align-items:center;gap:8px">
          <button class="btn btn-secondary btn-sm" @click="decreaseQty(item)">-</button>
          <span style="font-weight:600;min-width:20px;text-align:center">{{ item.qty }}</span>
          <button class="btn btn-secondary btn-sm" @click="item.qty++">+</button>
        </div>
        <div style="font-weight:600;min-width:70px;text-align:right">{{ fmt(item.sell_price * item.qty) }}</div>
        <button class="btn btn-danger btn-sm" @click="removeItem(item)">x</button>
      </div>
      <div style="border-top:1px solid var(--border);padding-top:12px;margin-top:12px">
        <div style="display:flex;justify-content:space-between;margin-bottom:8px">
          <span style="color:var(--text-secondary)">Итого</span>
          <span style="font-size:18px;font-weight:700">{{ fmt(total) }} сум</span>
        </div>
        <div class="form-group">
          <label class="form-label">Скидка</label>
          <input class="form-control" type="number" v-model.number="discount" />
        </div>
        <div class="form-group">
          <label class="form-label">Способ оплаты</label>
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px">
            <button v-for="m in methods" :key="m.value" class="btn btn-sm" :class="payMethod === m.value ? 'btn-primary' : 'btn-secondary'" @click="payMethod = m.value">{{ m.label }}</button>
          </div>
        </div>
        <button class="btn btn-primary btn-lg" @click="completeSale" :disabled="loading">{{ loading ? 'Обработка...' : 'Оплатить ' + fmt(Math.max(0, total - discount)) + ' сум' }}</button>
      </div>
    </div>
    <div v-if="successMsg" class="card" style="background:var(--green-bg);border-color:var(--green);text-align:center;margin-top:12px">
      <div style="font-weight:600;color:var(--green)">Продажа проведена</div>
      <div style="font-size:13px;color:var(--text-secondary)">Чек #{{ lastSaleId }}</div>
    </div>
    <div v-if="errorMsg" class="card" style="background:var(--red-bg);border-color:var(--red);text-align:center;margin-top:12px">
  <div style="font-weight:600;color:var(--red)">{{ errorMsg }}</div>
</div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../services/api'

const errorMsg = ref('')
const products = ref([]), search = ref(''), cart = ref([]), discount = ref(0), payMethod = ref('cash')
const loading = ref(false), successMsg = ref(false), lastSaleId = ref(null)
const methods = [{ label: 'Наличные', value: 'cash' }, { label: 'Карта', value: 'card' }, { label: 'QR', value: 'qr' }]
const filtered = computed(() => {
  if (!search.value) return products.value
  const s = search.value.toLowerCase()
  return products.value.filter(p => p.name.toLowerCase().includes(s) || (p.barcode || '').includes(s))
})
const cartCount = computed(() => cart.value.reduce((a, i) => a + i.qty, 0))
const total = computed(() => cart.value.reduce((a, i) => a + i.sell_price * i.qty, 0))
const fmt = (v) => Math.round(v || 0).toLocaleString('ru-RU')

function addItem(p) { const e = cart.value.find(i => i.id === p.id); if (e) { e.qty++; return } cart.value.push({ ...p, qty: 1 }) }
function decreaseQty(item) { if (item.qty > 1) item.qty--; else removeItem(item) }
function removeItem(item) { cart.value = cart.value.filter(i => i.id !== item.id) }

async function scanBarcode() { if (!search.value) return; try { const p = await api.getByBarcode(search.value); const prod = products.value.find(x => x.id === p.id); if (prod) addItem(prod); search.value = '' } catch {} }

async function completeSale() {
  if (cart.value.length === 0) return; loading.value = true
  try {
    const res = await api.createSale({ items: cart.value.map(i => ({ product_id: i.id, quantity: i.qty, price: i.sell_price })), discount: discount.value, payment_method: payMethod.value, cashier: localStorage.getItem('userName') || 'Кассир' })
    lastSaleId.value = res.id; successMsg.value = true; cart.value = []; discount.value = 0; products.value = await api.listProducts()
    setTimeout(() => successMsg.value = false, 3000)
  } catch (e) { errorMsg.value = 'Ошибка при оплате'; setTimeout(() => errorMsg.value = '', 3000) }

}

onMounted(async () => { products.value = await api.listProducts() })
</script>
