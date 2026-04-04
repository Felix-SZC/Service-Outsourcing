<template>
  <div class="register-page">
    <div class="global-bg" aria-hidden="true">
      <div class="bg-image" />
      <div class="bg-overlay" />
    </div>

    <div class="card">
      <div class="card-content-wrapper">
        <div class="left-overlay" />
        <div class="content-box">
          <h1 class="card-title">用户注册</h1>
          
          <div class="welcome-section">
            <p class="card-desc">
              加入凌云智感，开启实时航拍智能分析之旅
            </p>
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
                autocomplete="new-password"
              />
            </label>

            <label class="field">
              <span class="label">确认密码</span>
              <input
                v-model="form.confirm"
                type="password"
                class="input-line"
                placeholder=" "
                autocomplete="new-password"
              />
            </label>

            <div class="actions">
              <button type="submit" class="btn-primary" :disabled="loading">
                {{ loading ? '提交中…' : '立即注册' }}
              </button>
              
              <div class="foot">
                <span>已有账号？</span>
                <router-link class="link-login" to="/login">返回登录</router-link>
              </div>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()
const form = ref({ username: '', password: '', confirm: '' })
const loading = ref(false)

async function onSubmit() {
  if (!form.value.username.trim()) {
    ElMessage.warning('请输入用户名')
    return
  }
  if (!form.value.password) {
    ElMessage.warning('请输入密码')
    return
  }
  if (form.value.password !== form.value.confirm) {
    ElMessage.warning('两次输入的密码不一致')
    return
  }
  
  loading.value = true
  // 模拟注册请求
  await new Promise((r) => setTimeout(r, 800))
  ElMessage.success('注册成功，请登录')
  loading.value = false
  router.replace('/login')
}
</script>

<style scoped lang="scss">
// 保持变量与登录页一致
$primary: #0284c7;
$primary-light: #0ea5e9;
$bg-dark: #0f172a;
$text-dark: #475569;

.register-page {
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
  background: linear-gradient(110deg, rgba(255, 255, 255, 0.85) 0%, rgba(224, 242, 254, 0.5) 100%);
}

.card {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 460px; /* 注册表单内容多，宽度稍微收紧一点更显精致 */
  background: transparent;
  border-radius: 28px;
  overflow: hidden;
  box-shadow: 0 25px 50px -12px rgba(15, 23, 42, 0.1);
  backdrop-filter: blur(20px);
}

.card-content-wrapper {
  position: relative;
  padding: 45px 45px; /* 紧凑型 Padding */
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

.card-title {
  margin: 0;
  font-size: 2rem;
  font-weight: 800;
  color: $bg-dark;
  text-align: center;
  letter-spacing: -0.025em;
}

.welcome-section {
  margin: 10px 0 32px;
  text-align: center;
}

.card-desc {
  margin: 0;
  font-size: 0.9rem;
  color: $text-dark;
  line-height: 1.5;
}

.form {
  display: flex;
  flex-direction: column;
  gap: 22px; /* 紧凑型 Gap */
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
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
  padding: 8px 0;
  font-size: 1.05rem;
  color: $bg-dark;
  background: transparent;
  outline: none;
  transition: all 0.3s;
}

.input-line:focus {
  border-bottom-color: $primary;
}

.actions {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.btn-primary {
  width: 100%;
  border: none;
  cursor: pointer;
  padding: 14px;
  border-radius: 12px;
  font-size: 1.05rem;
  font-weight: 700;
  color: #fff;
  background: linear-gradient(135deg, $primary-light 0%, $primary 100%);
  box-shadow: 0 10px 20px -5px rgba(2, 132, 199, 0.4);
  transition: all 0.3s ease;
  
  &:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 15px 25px -5px rgba(2, 132, 199, 0.5);
  }
  
  &:disabled {
    opacity: 0.6;
    background: #94a3b8;
    box-shadow: none;
  }
}

.foot {
  text-align: center;
  font-size: 0.9rem;
  color: $text-dark;
  
  .link-login {
    color: $primary;
    font-weight: 700;
    text-decoration: none;
    margin-left: 5px;
    &:hover {
      text-decoration: underline;
    }
  }
}

@media (max-width: 480px) {
  .card-content-wrapper {
    padding: 40px 25px;
  }
}
</style>