<template>
  <AuthShell>
    <el-card class="glass-card" shadow="hover">
      <template #header>
        <div class="head">
          <span class="logo">凌云智感</span>
          <span class="sub">实时航拍智能分析系统</span>
        </div>
      </template>
      <el-form :model="form" label-position="top" @submit.prevent="onSubmit">
        <el-form-item label="登录身份">
          <el-radio-group v-model="form.role" class="role-group">
            <el-radio-button label="user">用户登录</el-radio-button>
            <el-radio-button label="admin">管理员登录</el-radio-button>
          </el-radio-group>
          <p class="role-hint">管理员可使用「登录统计」查看近期用户登录情况（演示）。</p>
        </el-form-item>
        <el-form-item label="账号">
          <el-input v-model="form.username" placeholder="任意账号均可登录（演示）" clearable />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password placeholder="任意密码" />
        </el-form-item>
        <el-button
          type="primary"
          class="w-full"
          size="large"
          :loading="loading"
          native-type="submit"
        >
          登录
        </el-button>
      </el-form>
      <div class="foot">
        <router-link to="/register">没有账号？去注册</router-link>
      </div>
    </el-card>
  </AuthShell>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import AuthShell from '@/components/auth/AuthShell.vue'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const user = useUserStore()

const form = ref({ username: '', password: '', role: 'user' })
const loading = ref(false)

async function onSubmit() {
  loading.value = true
  await new Promise((r) => setTimeout(r, 400))
  user.login({
    username: form.value.username || (form.value.role === 'admin' ? '管理员' : '用户'),
    role: form.value.role === 'admin' ? 'admin' : 'user',
  })
  ElMessage.success(form.value.role === 'admin' ? '管理员登录成功' : '登录成功')
  loading.value = false
  const redirect = route.query.redirect || '/'
  router.replace(redirect)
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
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  color: #0369a1;
}
.sub {
  font-size: 0.85rem;
  color: #475569;
}
.role-group {
  width: 100%;
  display: flex;
  :deep(.el-radio-button__inner) {
    width: 100%;
  }
}
.role-hint {
  margin: 8px 0 0;
  font-size: 12px;
  color: #64748b;
  line-height: 1.5;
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
    &:hover {
      text-decoration: underline;
    }
  }
}
</style>
