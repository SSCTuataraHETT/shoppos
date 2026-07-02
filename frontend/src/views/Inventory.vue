<template>
  <div>
    <div class="page-title">Склад</div>
    <div class="metric-grid" style="grid-template-columns:repeat(3,1fr)">
      <div class="metric-card"><div class="label">Всего SKU</div><div class="value">{{ summary.total_sku }}</div></div>
      <div class="metric-card"><div class="label">Сумма склада</div><div class="value">{{ fmt(summary.total_value) }}</div></div>
      <div class="metric-card"><div class="label">Критично</div><div class="value" style="color:var(--red)">{{ alerts.length }}</div></div>
    </div>
    <div style="display:flex;gap:8px;margin-bottom:16px">
      <input class="form-control" v-model="search" placeholder="Поиск..." @input="load" />
      <button class="btn btn-primary" @click="openModal()">+</button>
    </div>
    <div class="card" style="padding:0">
      <div class="table-wrap">
        <table>
          <thead><tr><th>Товар</th><th>Цена</th><th>Остаток</th><th></th></tr></thead>
          <tbody>
            <tr v-for="p in products" :key="p.id">
              <td><div style="font-weight:500">{{ p.name }}</div><div style="font-size:11px;color:var(--text-muted)">{{ p.barcode || '—' }}</div></td>
              <td style="font-weight:500">{{ fmt(p.sell_price) }}</td>
              <td><span class="status" :class="'status-' + p.stock_status">{{ p.stock }} шт</span></td>
              <td><button class="btn btn-secondary btn-sm" @click="openModal(p)">Изм</button><button class="btn btn-danger btn-sm" @click="confirmDelete(p)" style="margin-left:4px">Удл</button></td>
            </tr>
          </tbody>
        </table>
        <div class="mobile-list">
          <div v-for="p in products" :key="p.id" class="list-item">
            <div class="list-item-content">
              <div class="list-item-title">{{ p.name }}</div>
              <div class="list-item-subtitle">{{ p.barcode }} · {{ fmt(p.sell_price) }} сум</div>
            </div>
            <div class="list-item-right">
              <span class="status" :class="'status-' + p.stock_status">{{ p.stock }} шт</span>
              <div style="margin-top:6px"><button class="btn btn-secondary btn-sm" @click="openModal(p)">Изм</button><button class="btn btn-danger btn-sm" @click="confirmDelete(p)" style="margin-left:4px">Удл</button></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Add/Edit Modal -->
    <div v-if="modal" class="modal-overlay" @click="modal=false">
      <div class="card modal-content" @click.stop>
        <div style="font-size:16px;font-weight:600;margin-bottom:16px">{{ form.id ? 'Редактировать' : 'Добавить' }} товар</div>
        <div class="form-group"><label class="form-label">Название</label><input class="form-control" v-model="form.name" /></div>
        <div class="form-group"><label class="form-label">Штрих-код</label><input class="form-control" v-model="form.barcode" /></div>
        <div class="form-group"><label class="form-label">Категория</label><input class="form-control" v-model="form.category" /></div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
          <div class="form-group"><label class="form-label">Цена продажи</label><input class="form-control" type="number" v-model.number="form.sell_price" /></div>
          <div class="form-group"><label class="form-label">Себестоимость</label><input class="form-control" type="number" v-model.number="form.cost_price" /></div>
          <div class="form-group"><label class="form-label">Остаток</label><input class="form-control" type="number" v-model.number="form.stock" /></div>
          <div class="form-group"><label class="form-label">Мин. остаток</label><input class="form-control" type="number" v-model.number="form.min_stock" /></div>
        </div>
        <div style="display:flex;gap:10px;margin-top:8px">
          <button class="btn btn-primary" style="flex:1" @click="save">{{ form.id ? 'Сохранить' : 'Добавить' }}</button>
          <button class="btn btn-secondary" style="flex:1" @click="modal=false">Отмена</button>
        </div>
      </div>
    </div>

    <!-- Confirm Delete Modal -->
    <div v-if="deleteModal" class="modal-overlay" @click="deleteModal=false">
      <div class="card modal-content" style="max-width:360px;text-align:center" @click.stop>
        <div style="font-size:18px;font-weight:600;margin-bottom:8px">Удалить товар?</div>
        <div style="color:var(--text-secondary);font-size:14px;margin-bottom:20px">{{ deleteItem?.name }}</div>
        <div style="display:flex;gap:10px">
          <button class="btn btn-secondary" style="flex:1" @click="deleteModal=false">Отмена</button>
          <button class="btn btn-danger" style="flex:1" @click="doDelete">Удалить</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../services/api'

const products = ref([]), alerts = ref([]), summary = ref({ total_sku: 0, total_value: 0 })
const search = ref(''), modal = ref(false), form = ref({})
const deleteModal = ref(false), deleteItem = ref(null)

const fmt = (v) => Math.round(v || 0).toLocaleString('ru-RU')

async function load() { products.value = await api.listProducts(search.value) }
function openModal(p = null) { form.value = p ? { ...p } : { name: '', barcode: '', category: '', sell_price: 0, cost_price: 0, stock: 0, min_stock: 5 }; modal.value = true }
async function save() { if (form.value.id) await api.updateProduct(form.value.id, form.value); else await api.createProduct(form.value); modal.value = false; await load(); summary.value = await api.inventorySummary() }

function confirmDelete(p) { deleteItem.value = p; deleteModal.value = true }
async function doDelete() { if (!deleteItem.value) return; await api.deleteProduct(deleteItem.value.id); deleteModal.value = false; deleteItem.value = null; await load() }

onMounted(async () => { await load(); alerts.value = await api.stockAlerts(); summary.value = await api.inventorySummary() })
</script>

<style scoped>
.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.7); display: flex; align-items: center; justify-content: center; z-index: 200; padding: 16px; }
.modal-content { width: 100%; max-width: 420px; max-height: 90vh; overflow-y: auto; }
</style>