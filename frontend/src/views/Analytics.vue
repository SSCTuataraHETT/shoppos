<template>
  <div>
    <div class="page-title">Аналитика</div>
    <div class="ai-card">
      <div class="ai-tag">AI-анализ</div>
      <p>{{ aiText }}</p>
    </div>
    <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-bottom:16px">
      <div class="card" style="border-left:3px solid var(--accent)">
        <div style="font-size:12px;color:var(--text-secondary);margin-bottom:8px">Закупить</div>
        <div v-for="(item, i) in insights.restock" :key="i" style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid var(--border);font-size:13px">
          <span>{{ item.name }}</span><span style="color:var(--red);font-weight:500">{{ item.stock }} шт</span>
        </div>
        <div v-if="!insights.restock?.length" style="color:var(--text-muted);font-size:13px">Нет данных</div>
      </div>
      <div class="card" style="border-left:3px solid var(--green)">
        <div style="font-size:12px;color:var(--text-secondary);margin-bottom:8px">Сезонные тренды</div>
        <div v-for="(item, i) in insights.seasonal" :key="i" style="padding:6px 0;border-bottom:1px solid var(--border);font-size:13px">
          <div style="font-weight:500">{{ item.trend }}</div>
          <div style="font-size:12px;color:var(--text-muted);margin-top:2px">{{ item.recommendation }}</div>
        </div>
        <div v-if="!insights.seasonal?.length" style="color:var(--text-muted);font-size:13px">Нет данных</div>
      </div>
      <div class="card" style="border-left:3px solid var(--amber)">
        <div style="font-size:12px;color:var(--text-secondary);margin-bottom:8px">Риск оттока</div>
        <div v-for="(c, i) in insights.churn" :key="i" style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid var(--border);font-size:13px">
          <span>{{ c.name }}</span><span style="color:var(--amber)">{{ c.days_since }} дн.</span>
        </div>
        <div v-if="!insights.churn?.length" style="color:var(--text-muted);font-size:13px">Все активны</div>
      </div>
      <div class="card" style="border-left:3px solid var(--red)">
        <div style="font-size:12px;color:var(--text-secondary);margin-bottom:8px">Застой</div>
        <div v-for="(item, i) in insights.stale" :key="i" style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid var(--border);font-size:13px">
          <span>{{ item.name }}</span><span style="color:var(--red);font-weight:500">{{ item.days }} дн.</span>
        </div>
        <div v-if="!insights.stale?.length" style="color:var(--text-muted);font-size:13px">Нет застоя</div>
      </div>
    </div>
    <div class="card">
      <div style="font-size:14px;font-weight:600;margin-bottom:12px">AI-консультант</div>
      <div style="background:var(--bg-elevated);border-radius:var(--radius);padding:12px;min-height:100px;margin-bottom:12px;max-height:250px;overflow-y:auto">
        <div v-for="(msg, i) in chatHistory" :key="i" style="margin-bottom:10px">
          <div v-if="msg.role === 'user'" style="display:flex;justify-content:flex-end">
            <div style="background:var(--accent);color:#fff;padding:8px 12px;border-radius:12px 12px 2px 12px;font-size:13px;max-width:80%">{{ msg.text }}</div>
          </div>
          <div v-else style="display:flex;justify-content:flex-start">
            <div style="background:var(--bg-card);border:1px solid var(--border);padding:8px 12px;border-radius:12px 12px 12px 2px;font-size:13px;max-width:80%;white-space:pre-wrap">{{ msg.text }}</div>
          </div>
        </div>
        <div v-if="chatLoading" style="display:flex;gap:4px;padding:8px 12px">
          <div style="width:6px;height:6px;background:var(--text-muted);border-radius:50%;animation:blink 1s infinite"></div>
          <div style="width:6px;height:6px;background:var(--text-muted);border-radius:50%;animation:blink 1s infinite .2s"></div>
          <div style="width:6px;height:6px;background:var(--text-muted);border-radius:50%;animation:blink 1s infinite .4s"></div>
        </div>
      </div>
      <div style="display:flex;gap:8px">
        <input class="form-control" v-model="chatInput" placeholder="Задай вопрос..." @keyup.enter="sendChat" style="flex:1" />
        <button class="btn btn-primary" @click="sendChat" :disabled="chatLoading">Отпр</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../services/api'

const insights = ref({ restock: [], seasonal: [], churn: [], stale: [] })
const chatHistory = ref([{ role: 'ai', text: 'Здравствуйте. Я AI-аналитик вашего магазина. Задайте вопрос о продажах, товарах или клиентах.' }])
const chatInput = ref(''), chatLoading = ref(false), aiText = ref('Анализируем данные...')

onMounted(async () => {
  try { insights.value = await api.aiInsights(); if (insights.value.seasonal?.[0]) aiText.value = insights.value.seasonal[0].recommendation } catch (e) { console.error(e) }
})

async function sendChat() {
  if (!chatInput.value.trim() || chatLoading.value) return
  const q = chatInput.value.trim(); chatHistory.value.push({ role: 'user', text: q }); chatInput.value = ''; chatLoading.value = true
  try { const res = await api.aiChat(q); chatHistory.value.push({ role: 'ai', text: res.answer || res }) } catch (e) { chatHistory.value.push({ role: 'ai', text: 'Ошибка соединения' }) } finally { chatLoading.value = false }
}
</script>

<style>@keyframes blink{0%,100%{opacity:0.3}50%{opacity:1}}</style>
