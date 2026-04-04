<template>
  <div class="login-page">
    <div class="global-bg" aria-hidden="true">
      <div class="bg-image" />
      <div class="bg-overlay" />
    </div>

    <div class="card">
      <div class="card-content-wrapper">
        <div class="left-overlay" />
        <div class="content-box">
          <h1 class="card-title">管理员登录</h1>
          
          <div class="welcome-section">
            <p class="card-desc">
              请输入管理员专用账号和密码。
            </p>
          </div>

          <form class="form" @submit.prevent="onSubmit">
            <div class="field">
              <input
                v-model="form.username"
                type="text"
                class="input-line"
                id="admin_username"
                placeholder=" "
                autocomplete="username"
              />
              <label for="admin_username" class="label">管理员账号</label>
            </div>
            <div class="field">
              <input
                v-model="form.password"
                type="password"
                class="input-line"
                id="admin_password"
                placeholder=" "
                autocomplete="current-password"
              />
              <label for="admin_password" class="label">密码</label>
            </div>

            <div class="actions">
              <button type="submit" class="btn-primary" :disabled="loading">
                {{ loading ? '登录中…' : '登录' }}
              </button>
              <router-link to="/login" class="link-back">返回用户登录</router-link>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user' // 新增

const router = useRouter()
const route = useRoute()
const user = useUserStore()

const form = ref({ username: '', password: '' })
const loading = ref(false)

async function onSubmit() {
  loading.value = true
  await new Promise((r) => setTimeout(r, 400))

  const { success, message } = user.login({
    username: form.value.username,
    password: form.value.password,
    role: 'admin'
  });

  if (success) {
    ElMessage.success('管理员登录成功')
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/admin/users'
    router.replace(redirect)
  } else {
    ElMessage.error(message || '登录失败')
  }
  loading.value = false
}
</script>

<style scoped lang="scss">
@import '@/assets/styles/login-shared.scss';
</style>
