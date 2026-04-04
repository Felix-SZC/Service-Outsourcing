<template>
  <header class="app-header">
    <div class="brand" @click="$router.push('/dashboard')">
      <span class="dot" />
      <span>凌云智感</span>
    </div>
    <nav class="nav">
      <router-link to="/dashboard">主页面</router-link>
      <router-link to="/about-us">关于我们</router-link>
      <router-link to="/about-model">关于模型</router-link>
      <router-link to="/usage">使用方法</router-link>
      <router-link to="/history">历史记录</router-link>
      <router-link v-if="user.isAdmin" to="/admin/login-stats" class="admin-link">登录统计</router-link>
    </nav>
    <div class="right">
      <el-tag v-if="user.isAdmin" type="warning" size="small" effect="light">管理员</el-tag>
      <span class="user">{{ user.profile?.username || '用户' }}</span>
      <el-button text type="primary" @click="logout">退出</el-button>
    </div>
  </header>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const user = useUserStore()

function logout() {
  user.logout()
  router.push({ name: 'Welcome' })
}
</script>

<style scoped lang="scss">
.app-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 28px;
  border-bottom: 1px solid rgba(14, 165, 233, 0.35);
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(12px);
  box-shadow: 0 2px 16px rgba(14, 116, 179, 0.08);
  position: sticky;
  top: 0;
  z-index: 50;
  flex-wrap: wrap;
  gap: 12px;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  color: #0369a1;
  cursor: pointer;
}
.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #0ea5e9;
  box-shadow: 0 0 10px rgba(14, 165, 233, 0.7);
}
.nav {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  align-items: center;
  a {
    color: #475569;
    text-decoration: none;
    font-size: 0.92rem;
    font-weight: 500;
    transition: color 0.2s;
    &.router-link-active {
      color: #0369a1;
      font-weight: 700;
    }
    &:hover {
      color: #0c4a6e;
    }
  }
}
.admin-link {
  color: #b45309 !important;
  font-weight: 600 !important;
}
.right {
  display: flex;
  align-items: center;
  gap: 10px;
}
.user {
  color: #334155;
  font-size: 0.9rem;
}
</style>
