<template>
  <div class="register-page login-page">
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
                autocomplete="new-password"
              />
              <label for="password" class="label">密码</label>
            </div>

            <div class="field">
              <input
                v-model="form.confirm"
                type="password"
                class="input-line"
                id="confirm_password"
                placeholder=" "
                autocomplete="new-password"
              />
              <label for="confirm_password" class="label">确认密码</label>
            </div>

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
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()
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
  await new Promise((r) => setTimeout(r, 400))
  
  const { success, message } = userStore.register({
    username: form.value.username.trim(),
    password: form.value.password,
  })

  if (success) {
    ElMessage.success('注册成功，请登录')
    router.replace('/login')
  } else {
    ElMessage.error(message)
  }
  loading.value = false
}
</script>

<style scoped lang="scss">
@import '@/assets/styles/login-shared.scss';

// Unique styles for Register.vue can be added here if needed
// For example, adjusting the card width for more fields:
.card {
  max-width: 460px;
}
.card-content-wrapper {
  padding: 45px 45px;
}
.form {
  gap: 22px;
}
.field {
  gap: 6px;
}
.input-line {
  padding: 8px 0;
  font-size: 1.05rem;
}
.actions {
  margin-top: 10px;
}
.btn-primary {
  padding: 14px;
  border-radius: 12px;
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