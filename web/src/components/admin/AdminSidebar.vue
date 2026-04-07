<template>
  <div class="admin-sidebar">
    <div class="logo">
      <span class="logo-text">凌云智感 · 后台</span>
    </div>
    <el-menu
      :default-active="activeMenu"
      class="admin-menu"
      background-color="#001529"
      text-color="rgba(255, 255, 255, 0.65)"
      active-text-color="#ffffff"
      :router="true"
    >
      <el-menu-item index="/admin/users">
        <el-icon><User /></el-icon>
        <span>用户管理</span>
      </el-menu-item>
      <el-menu-item index="/admin/tasks">
        <el-icon><Cpu /></el-icon>
        <span>数据处理</span>
      </el-menu-item>
      <el-menu-item index="/admin/feedback">
        <el-icon><ChatDotRound /></el-icon>
        <span>反馈管理</span>
      </el-menu-item>
    </el-menu>
    <div class="sidebar-footer">
      <el-button type="danger" plain @click="logout">
        <el-icon><SwitchButton /></el-icon>
        <span>退出登录</span>
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { User, Cpu, SwitchButton, ChatDotRound } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const route = useRoute()
const user = useUserStore()

const activeMenu = computed(() => {
  return route.path
})

function logout() {
  user.logout()
  router.push({ name: 'Welcome' })
}
</script>

<style scoped lang="scss">
.admin-sidebar {
  width: 208px;
  height: 100vh;
  background-color: #001529;
  display: flex;
  flex-direction: column;
  transition: width 0.3s;
}

.logo {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  .logo-text {
    color: white;
    font-size: 18px;
    font-weight: 600;
    margin-left: 8px;
  }
}

.admin-menu {
  border-right: none;
  flex-grow: 1;

  .el-menu-item {
    &.is-active {
      background-color: #1890ff !important;
    }
    &:hover {
      background-color: #000c17;
    }
  }
}

.sidebar-footer {
  padding: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  .el-button {
    width: 100%;
  }
}
</style>
