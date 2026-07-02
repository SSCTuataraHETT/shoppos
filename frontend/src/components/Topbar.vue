<template>
  <header class="topbar">
    <div class="topbar-title">{{ title }}</div>
    <div class="topbar-right">
      <span style="font-size:12px;color:var(--text-muted)">{{ now }}</span>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
defineProps(['title'])
const time = ref(new Date())
onMounted(() => setInterval(() => time.value = new Date(), 60000))
const now = computed(() => time.value.toLocaleDateString('ru-RU', { day: 'numeric', month: 'long' }))
</script>
