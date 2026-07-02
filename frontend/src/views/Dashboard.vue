<template>
  <div>
    <div v-if="isMobile" style="font-size:13px;color:var(--text-secondary);margin-bottom:12px">Сегодня, {{ todayDate }}</div>
    <div class="metric-grid">
      <div class="metric-card">
        <div class="label">Выручка</div>
        <div class="value">{{ fmt(stats.total) }}</div>
        <div class="badge" :class="stats.growth_percent >= 0 ? 'badge-green' : 'badge-red'">{{ stats.growth_percent >= 0 ? '+' : '' }}{{ stats.growth_percent }}% вчера</div>
      </div>
      <div class="metric-card">
        <div class="label">Продажи</div>
        <div class="value">{{ stats.count }}</div>
        <div class="badge badge-blue">чеков</div>
      </div>
      <div class="metric-card">
        <div class="label">Средний чек</div>
        <div class="value">{{ fmt(stats.avg_check) }}</div>
        <div class="badge badge-blue">сум</div>
      </div>
      <div class="metric-card">
        <div class="label">Прибыль</div>
        <div class="value">{{ fmt(monthSummary.net_profit) }}</div>
        <div class="badge badge-green">{{ monthSummary.margin_pct }}% маржа</div>
      </div>
    </div>
    <div class="ai-card">
      <div class="ai-tag">AI-анализ</div>
      <p>{{ aiText }}</p>
    </div>
    <div class="page-title" style="font-size:16px;margin-bottom:12px">Топ товары</div>
    <div class="card" style="padding:0">
      <div class="table-wrap">
        <table>
          <thead><tr><th>Товар</th><th>Продано</th><th>Выручка</th></tr></thead>
          <tbody>
            <tr v-for="(p, i) in topProducts.slice(0,5)" :key="i">
              <td><div style="font-weight:500">{{ p.name }}</div></td>
              <td>{{ p.qty_sold }} шт</td>
              <td style="font-weight:600">{{ fmt(p.revenue) }}</td>
            </tr>
          </tbody>
        </table>
        <div class="mobile-list">
          <div v-for="(p, i) in topProducts.slice(0,5)" :key="i" class="list-item">
            <div class="list-item-avatar" style="background:var(--accent-bg);color:var(--accent-light);font-weight:600">{{ p.name.charAt(0) }}</div>
            <div class="list-item-content">
              <div class="list-item-title">{{ p.name }}</div>
              <div class="list-item-subtitle">{{ p.qty_sold }} шт продано</div>
            </div>
            <div class="list-item-right"><div class="list-item-price">{{ fmt(p.revenue) }}</div></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { api } from '../services/api'

const stats = ref({ total: 0, count: 0, avg_check: 0, growth_percent: 0 })
const topProducts = ref([])
const monthSummary = ref({ net_profit: 0, margin_pct: 0 })
const aiText = ref('Анализируем данные...')
const isMobile = computed(() => window.innerWidth <= 768)
const todayDate = computed(() => new Date().toLocaleDateString('ru-RU', { day: 'numeric', month: 'long', year: 'numeric' }))
const fmt = (v) => Math.round(v || 0).toLocaleString('ru-RU')

onMounted(async () => {
  try {
    const [s, t, m] = await Promise.all([api.todayStats(), api.topProducts('month'), api.summary('month')])
    stats.value = s; topProducts.value = Array.isArray(t) ? t : []; monthSummary.value = m || { net_profit: 0, margin_pct: 0 }
    const ai = await api.aiInsights()
    if (ai.seasonal?.length) aiText.value = ai.seasonal[0].recommendation
  } catch (e) { console.error(e) }
})
</script>
