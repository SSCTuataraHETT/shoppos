<template>
  <div style="min-height:100vh;display:flex;align-items:center;justify-content:center;background:var(--bg);padding:16px">
    <div class="card" style="width:100%;max-width:360px">
      <div style="text-align:center;margin-bottom:28px">
        <div style="width:56px;height:56px;background:var(--accent);border-radius:14px;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:700;color:#fff;margin:0 auto 16px">S</div>
        <h1 style="font-size:22px;font-weight:700;margin-bottom:4px;color:var(--text-primary)">ShopPOS</h1>
        <p style="color:var(--text-muted);font-size:13px">Система управления магазином</p>
      </div>
      <div class="form-group">
        <label class="form-label">Логин</label>
        <input class="form-control" v-model="username" placeholder="admin" @keyup.enter="login" />
      </div>
      <div class="form-group">
        <label class="form-label">Пароль</label>
        <input class="form-control" type="password" v-model="password" placeholder="admin123" @keyup.enter="login" />
      </div>
      <p v-if="error" style="color:var(--red);font-size:12px;margin-bottom:10px">{{ error }}</p>
      <button class="btn btn-primary btn-lg" @click="login" :disabled="loading">{{ loading ? 'Вход...' : 'Войти' }}</button>
      <p style="margin-top:16px;font-size:12px;color:var(--text-muted);text-align:center">admin / admin123 · cashier / cashier123</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../services/api'

const router = useRouter()
const username = ref('admin')
const password = ref('admin123')
const error = ref('')
const loading = ref(false)

async function login() {
  error.value = ''; loading.value = true
  try {
    const res = await api.login(username.value, password.value)
    localStorage.setItem('token', res.token)
    localStorage.setItem('userName', res.name)
    localStorage.setItem('role', res.role)
    router.push('/')
  } catch (e) { error.value = e.detail || 'Ошибка входа' }
  finally { loading.value = false }
}
</script>
