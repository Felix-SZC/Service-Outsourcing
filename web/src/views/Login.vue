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
          <h1 class="card-title">登录</h1>
          
          <div class="welcome-section">
            <p class="card-desc">
              欢迎使用实时航拍智能分析系统，请输入账号密码！
            </p>
            <div class="register-hint">
              <span>还没有账号？</span>
              <router-link class="link-register" to="/register">立即注册</router-link>
            </div>
          </div>

          <form class="form" @submit.prevent="onSubmit">
            <div class="field">
              <input
                v-model="form.username"
                type="text"
                class="input-line"
                id="username"
                placeholder=" "
                autocomplete="username"
              />
              <label for="username" class="label">用户名</label>
            </div>
            <div class="field">
              <input
                v-model="form.password"
                type="password"
                class="input-line"
                id="password"
                placeholder=" "
                autocomplete="current-password"
              />
              <label for="password" class="label">密码</label>
            </div>

            <div class="privacy-row">
              <label class="check-wrap">
                <input v-model="agreePrivacy" type="checkbox" class="check" />
                <span>是否同意用户隐私保护协议</span>
              </label>
              <router-link class="privacy-link" :to="{ name: 'Privacy' }" target="_blank">
                查看用户隐私保护协议
              </router-link>
            </div>

            <div class="actions">
              <button type="submit" class="btn-primary" :disabled="loading">
                {{ loading ? '登录中…' : '登录' }}
              </button>
              <router-link to="/admin/login" class="link-admin">管理员由此登录</router-link>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const user = useUserStore()

const form = ref({ username: '', password: '', role: 'user' })
const loading = ref(false)
const agreePrivacy = ref(false)

onMounted(() => {
  if (route.query.admin === '1' || route.query.role === 'admin') {
    // 之前可能用于切换状态，现在跳转到独立页面
    router.replace('/admin/login');
  }
})

  async function onSubmit() {
    if (!agreePrivacy.value) {
      ElMessage.warning('请先勾选并同意隐私协议')
      return
    }
    loading.value = true
    await new Promise((r) => setTimeout(r, 600))
    
    const { success, message } = user.login({
      username: form.value.username,
      password: form.value.password,
    })

    if (success) {
      ElMessage.success('登录成功')
      loading.value = false
      const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : '/'
      router.replace(redirect || '/dashboard')
    } else {
      ElMessage.error(message || '登录失败')
      loading.value = false
    }
  }
</script>

<style scoped lang="scss">
@import '@/assets/styles/login-shared.scss';
</style>