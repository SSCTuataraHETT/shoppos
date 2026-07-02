<template>
  <div>
    <div class="page-title">Клиенты</div>
    <div class="metric-grid" style="grid-template-columns:repeat(4,1fr)">
      <div class="metric-card"><div class="label">Всего</div><div class="value">{{ tierStats.total }}</div></div>
      <div class="metric-card"><div class="label">VIP</div><div class="value" style="color:var(--accent)">{{ tierStats.tiers?.VIP || 0 }}</div></div>
      <div class="metric-card"><div class="label">Gold</div><div class="value" style="color:var(--amber)">{{ tierStats.tiers?.Gold || 0 }}</div></div>
      <div class="metric-card"><div class="label">Silver</div><div class="value">{{ (tierStats.tiers?.Silver||0) + (tierStats.tiers?.Base||0) }}</div></div>
    </div>
    <div style="display:flex;gap:8px;margin-bottom:16px">
      <input class="form-control" v-model="search" placeholder="Поиск..." @input="load" />
      <button class="btn btn-primary" @click="openModal()">+</button>
    </div>
    <div class="card" style="padding:0">
      <div class="table-wrap">
        <table>
          <thead><tr><th>Клиент</th><th>Уровень</th><th>Баллы</th><th></th></tr></thead>
          <tbody>
            <tr v-for="c in customers" :key="c.id" @click="viewCustomer(c)" style="cursor:pointer">
              <td><div style="font-weight:500">{{ c.name }}</div><div style="font-size:11px;color:var(--text-muted)">{{ c.phone || '—' }}</div></td>
              <td><span class="badge" :class="tierBadge(c.tier)">{{ c.tier }}</span></td>
              <td style="font-weight:600;color:var(--accent)">{{ c.loyalty_points }}</td>
              <td><button class="btn btn-secondary btn-sm" @click.stop="openModal(c)">Изм</button></td>
            </tr>
          </tbody>
        </table>
        <div class="mobile-list">
          <div v-for="c in customers" :key="c.id" class="list-item" @click="viewCustomer(c)">
            <div class="list-item-avatar" style="background:var(--accent-bg);color:var(--accent-light);font-weight:600">{{ initials(c.name) }}</div>
            <div class="list-item-content">
              <div class="list-item-title">{{ c.name }}</div>
              <div class="list-item-subtitle">{{ c.phone }} · {{ c.tier }}</div>
            </div>
            <div class="list-item-right"><div class="list-item-price">{{ c.loyalty_points }} pts</div></div>
          </div>
        </div>
      </div>
    </div>
    <div v-if="modal" style="position:fixed;inset:0;background:rgba(0,0,0,.7);display:flex;align-items:center;justify-content:center;z-index:200;padding:16px">
      <div class="card" style="width:100%;max-width:400px">
        <div style="font-size:16px;font-weight:600;margin-bottom:16px">{{ form.id ? 'Редактировать' : 'Добавить' }} клиента</div>
        <div class="form-group"><label class="form-label">Имя</label><input class="form-control" v-model="form.name" /></div>
        <div class="form-group"><label class="form-label">Телефон</label><input class="form-control" v-model="form.phone" /></div>
        <div class="form-group"><label class="form-label">Email</label><input class="form-control" v-model="form.email" /></div>
        <div style="display:flex;gap:10px">
          <button class="btn btn-primary" style="flex:1" @click="save">Сохранить</button>
          <button class="btn btn-secondary" style="flex:1" @click="modal=false">Отмена</button>
        </div>
      </div>
    </div>
    <div v-if="detailCustomer" style="position:fixed;inset:0;background:rgba(0,0,0,.7);display:flex;align-items:center;justify-content:center;z-index:200;padding:16px">
      <div class="card" style="width:100%;max-width:480px;max-height:90vh;overflow-y:auto">
        <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px">
          <div style="width:48px;height:48px;background:var(--accent-bg);color:var(--accent-light);border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:600">{{ initials(detailCustomer.name) }}</div>
          <div style="flex:1">
            <div style="font-size:16px;font-weight:600">{{ detailCustomer.name }}</div>
            <div style="font-size:12px;color:var(--text-muted)">{{ detailCustomer.phone }}</div>
          </div>
          <button @click="detailCustomer=null" style="background:none;border:none;color:var(--text-muted);font-size:20px;cursor:pointer">x</button>
        </div>
        <div class="metric-grid" style="grid-template-columns:repeat(3,1fr);margin-bottom:16px">
          <div class="metric-card" style="padding:10px"><div class="label">Потрачено</div><div style="font-weight:600">{{ fmt(detailCustomer.total_spent) }}</div></div>
          <div class="metric-card" style="padding:10px"><div class="label">Баллы</div><div style="font-weight:600;color:var(--accent)">{{ detailCustomer.loyalty_points }}</div></div>
          <div class="metric-card" style="padding:10px"><div class="label">Покупки</div><div style="font-weight:600">{{ detailCustomer.recent_sales?.length || 0 }}</div></div>
        </div>
        <div style="font-size:14px;font-weight:600;margin-bottom:10px">История</div>
        <div v-for="s in detailCustomer.recent_sales" :key="s.id" style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--border)">
          <span style="font-size:13px">{{ fmtDate(s.date) }}</span>
          <span style="font-weight:600">{{ fmt(s.total) }} сум</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../services/api'

const customers = ref([]), tierStats = ref({ total: 0, tiers: {} }), search = ref(''), modal = ref(false), form = ref({}), detailCustomer = ref(null)
const fmt = (v) => Math.round(v || 0).toLocaleString('ru-RU')
const fmtDate = (d) => d ? new Date(d).toLocaleDateString('ru-RU') : '—'
const initials = (n) => n?.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase() || '?'
const tierBadge = (t) => ({ VIP: 'badge-blue', Gold: 'badge-amber', Silver: 'badge-blue', Base: '' }[t] || '')

async function load() { customers.value = await api.listCustomers(search.value) }
function openModal(c = null) { form.value = c ? { ...c } : { name: '', phone: '', email: '' }; modal.value = true }
async function save() { if (form.value.id) await api.updateCustomer(form.value.id, form.value); else await api.createCustomer(form.value); modal.value = false; await load() }
async function viewCustomer(c) { detailCustomer.value = await api.getCustomer(c.id) }

onMounted(async () => { await load(); tierStats.value = await api.tierStats() })
</script>
