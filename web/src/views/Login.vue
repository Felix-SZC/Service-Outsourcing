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
            <label class="field">
              <span class="label">用户名</span>
              <input
                v-model="form.username"
                type="text"
                class="input-line"
                placeholder=" "
                autocomplete="username"
              />
            </label>
            <label class="field">
              <span class="label">密码</span>
              <input
                v-model="form.password"
                type="password"
                class="input-line"
                placeholder=" "
                autocomplete="current-password"
              />
            </label>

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
              <button type="button" class="link-admin" @click="setAdminMode">
                管理员由此登录
              </button>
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

const router = useRouter()
const route = useRoute()

const form = ref({ username: '', password: '', role: 'user' })
const loading = ref(false)
const agreePrivacy = ref(false)

onMounted(() => {
  if (route.query.admin === '1' || route.query.role === 'admin') {
    form.value.role = 'admin'
  }
})

function setAdminMode() {
  form.value.role = 'admin'
  ElMessage.info('已切换为管理员登录')
}

async function onSubmit() {
  if (!agreePrivacy.value) {
    ElMessage.warning('请先勾选并同意隐私协议')
    return
  }
  loading.value = true
  await new Promise((r) => setTimeout(r, 600))
  ElMessage.success('登录成功')
  loading.value = false
  router.replace('/')
}
</script>

<style scoped lang="scss">
$primary: #0284c7; // 主色调
$primary-light: #0ea5e9;
$cyan: #06b6d4;
$bg-dark: #0f172a;
$text-dark: #475569;

.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 32px 16px;
  position: relative;
  overflow: hidden;
  background: #f0f9ff;
}

.global-bg {
  position: absolute;
  inset: 0;
  z-index: 0;
}
.bg-image {
  position: absolute;
  inset: 0;
  background: url('/landing-bg.jpg') no-repeat center center / cover;
}
.bg-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(110deg, rgba(255, 255, 255, 0.8) 0%, rgba(224, 242, 254, 0.4) 100%);
}

.card {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 480px; 
  background: transparent;
  border-radius: 28px;
  overflow: hidden;
  box-shadow: 0 25px 50px -12px rgba(15, 23, 42, 0.1);
  backdrop-filter: blur(20px);
}

.card-content-wrapper {
  position: relative;
  padding: 40px 40px;
}

.left-overlay {
  position: absolute;
  inset: 0;
  background: rgba(255, 255, 255, 0.92);
  z-index: 0;
}

.content-box {
  position: relative;
  z-index: 1;
}

/* 💡 标题居中调整 */
.card-title {
  margin: 0;
  font-size: 2.25rem;
  font-weight: 800;
  color: $bg-dark;
  text-align: center;
  letter-spacing: -0.025em;
}

/* 💡 欢迎区域居中 */
.welcome-section {
  margin: 16px 0 40px;
  text-align: center;
}

.card-desc {
  margin: 0;
  font-size: 0.95rem;
  color: $text-dark;
  line-height: 1.6;
}

.register-hint {
  margin-top: 10px;
  font-size: 0.9rem;
  color: $text-dark;
  
  .link-register {
    color: $primary;
    font-weight: 700;
    text-decoration: none;
    margin-left: 6px;
    &:hover {
      text-decoration: underline;
    }
  }
}

.form {
  display: flex;
  flex-direction: column;
  gap: 28px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.label {
  font-size: 0.8rem;
  color: #64748b;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.input-line {
  width: 100%;
  border: none;
  border-bottom: 2px solid #e2e8f0;
  padding: 10px 0;
  font-size: 1.1rem;
  color: $bg-dark;
  background: transparent;
  outline: none;
  transition: all 0.3s;
}
.input-line:focus {
  border-bottom-color: $primary;
}

.privacy-row {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 10px;
}
.check-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 0.85rem;
  color: $text-dark;
  cursor: pointer;
}
.privacy-link {
  font-size: 0.85rem;
  color: $primary;
  text-decoration: none;
  &:hover { text-decoration: underline; }
}

.actions {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

/* 💡 登录按钮：调整为渐变蓝色调，增加质感 */
.btn-primary {
  width: 100%;
  border: none;
  cursor: pointer;
  padding: 16px;
  border-radius: 14px;
  font-size: 1.05rem;
  font-weight: 700;
  color: #fff;
  background: linear-gradient(135deg, $primary-light 0%, $primary 100%);
  box-shadow: 0 10px 20px -5px rgba(2, 132, 199, 0.4);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  
  &:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 15px 25px -5px rgba(2, 132, 199, 0.5);
    filter: brightness(1.05);
  }
  
  &:active:not(:disabled) {
    transform: translateY(0);
  }

  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    background: #94a3b8;
    box-shadow: none;
  }
}

.link-admin {
  background: none;
  border: none;
  color: #94a3b8;
  font-size: 0.85rem;
  text-decoration: none;
  cursor: pointer;
  align-self: center;
  transition: color 0.2s;
  &:hover { color: $bg-dark; }
}

@media (max-width: 480px) {
  .card-content-wrapper {
    padding: 50px 30px;
  }
}
</style>