<template>
  <div v-if="isLogin" class="app">
    <router-view />
  </div>
  <div v-else-if="!isMobile" class="desktop-layout">
    <aside class="desktop-sidebar">
      <div class="sidebar-logo">
        <div class="logo-icon">S</div>
        <span class="logo-text">ShopPOS</span>
      </div>
      <nav class="sidebar-nav">
        <div class="nav-section-label">Основное</div>
        <router-link v-for="link in navLinks" :key="link.to" :to="link.to" class="nav-link" :class="{ active: $route.path === link.to }">
          <component :is="link.icon" /> {{ link.label }}
        </router-link>
      </nav>
      <div class="sidebar-footer">
        <div style="font-size:12px;color:var(--text-muted);margin-bottom:8px">{{ userName }}</div>
        <button class="btn btn-secondary btn-sm" style="width:100%" @click="logout">Выйти</button>
      </div>
    </aside>
    <div class="desktop-main">
      <header class="topbar">
        <div class="topbar-title">{{ pageTitle }}</div>
        <div class="topbar-right">
          <span style="font-size:12px;color:var(--text-muted)">{{ today }}</span>
        </div>
      </header>
      <div class="page">
        <router-view v-slot="{ Component }">
          <transition name="fade"><component :is="Component" /></transition>
        </router-view>
      </div>
    </div>
  </div>
  <div v-else class="app">
    <header class="mobile-header">
      <div style="display:flex;align-items:center;gap:10px">
        <div class="mobile-header-icon">S</div>
        <span class="mobile-header-title">{{ pageTitle }}</span>
      </div>
      <div class="mobile-header-icon" @click="logout">→</div>
    </header>
    <main class="page">
      <router-view v-slot="{ Component }">
        <transition name="fade"><component :is="Component" /></transition>
      </router-view>
    </main>
    <nav class="bottom-nav">
      <div class="bottom-nav-inner">
        <router-link v-for="link in navLinks" :key="link.to" :to="link.to" class="bottom-nav-item" :class="{ active: $route.path === link.to }">
          <component :is="link.icon" />
          <span>{{ link.label }}</span>
        </router-link>
      </div>
    </nav>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const isLogin = computed(() => route.path === '/login')
const isMobile = ref(false)
const userName = computed(() => localStorage.getItem('userName') || 'Администратор')

const pageTitle = computed(() => {
  const t = { '/': 'Главная', '/pos': 'Касса', '/inventory': 'Склад', '/customers': 'Клиенты', '/analytics': 'Аналитика' }
  return t[route.path] || 'ShopPOS'
})
const today = computed(() => new Date().toLocaleDateString('ru-RU', { day: 'numeric', month: 'long' }))

function checkMobile() { isMobile.value = window.innerWidth <= 768 }
function logout() { localStorage.clear(); router.push('/login') }

onMounted(() => { checkMobile(); window.addEventListener('resize', checkMobile) })
onUnmounted(() => window.removeEventListener('resize', checkMobile))

const IconHome = { template: `<svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/></svg>` }
const IconPOS = { template: `<svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M9 7H6a2 2 0 00-2 2v9a2 2 0 002 2h12a2 2 0 002-2V9a2 2 0 00-2-2h-3m-1 4l-3 3m0 0l-3-3m3 3V4"/></svg>` }
const IconBox = { template: `<svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4"/></svg>` }
const IconUsers = { template: `<svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z"/></svg>` }
const IconChart = { template: `<svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/></svg>` }

const navLinks = [
  { to: '/', label: 'Главная', icon: IconHome },
  { to: '/pos', label: 'Касса', icon: IconPOS },
  { to: '/inventory', label: 'Склад', icon: IconBox },
  { to: '/customers', label: 'Клиенты', icon: IconUsers },
  { to: '/analytics', label: 'Аналитика', icon: IconChart },
]
</script>
