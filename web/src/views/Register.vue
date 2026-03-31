<template>
  <AuthShell>
    <el-card class="glass-card" shadow="hover">
      <template #header>
        <div class="head">
          <span class="logo">创建账号</span>
          <span class="sub">注册后跳转登录页（演示）</span>
        </div>
      </template>
      <el-form :model="form" label-position="top" @submit.prevent="onSubmit">
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="用户名" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="form.email" placeholder="邮箱" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password />
        </el-form-item>
        <el-button type="primary" class="w-full" size="large" :loading="loading" native-type="submit">
          注册
        </el-button>
      </el-form>
      <div class="foot">
        <router-link to="/login">已有账号？去登录</router-link>
      </div>
    </el-card>
  </AuthShell>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import AuthShell from '@/components/auth/AuthShell.vue'

const router = useRouter()
const form = ref({ username: '', email: '', password: '' })
const loading = ref(false)

async function onSubmit() {
  loading.value = true
  await new Promise((r) => setTimeout(r, 500))
  ElMessage.success('注册成功，请登录')
  loading.value = false
  router.replace({ name: 'Login' })
}
</script>

<style scoped lang="scss">
.glass-card {
  background: rgba(255, 255, 255, 0.92) !important;
  border-radius: 16px !important;
  border: 1px solid rgba(14, 165, 233, 0.35) !important;
  box-shadow: 0 8px 32px rgba(14, 116, 179, 0.12) !important;
}
.head {
  display: flex;
  flex-direction: column;
  gap: 6px;
  text-align: center;
}
.logo {
  font-size: 1.35rem;
  font-weight: 700;
  color: #0369a1;
}
.sub {
  font-size: 0.85rem;
  color: #475569;
}
.w-full {
  width: 100%;
  margin-top: 8px;
}
.foot {
  margin-top: 16px;
  text-align: center;
  a {
    color: #38bdf8;
    text-decoration: none;
  }
}
</style>
