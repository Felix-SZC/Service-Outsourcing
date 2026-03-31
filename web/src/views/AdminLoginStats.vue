<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <h2 class="h2">用户登录统计</h2>
      <p class="sub">查看系统内用户登录情况（演示数据）。</p>
      <el-card class="card" shadow="never">
        <div class="toolbar">
          <span class="label">时间范围</span>
          <el-radio-group v-model="range" size="default">
            <el-radio-button label="hour">近一小时</el-radio-button>
            <el-radio-button label="day">近一天</el-radio-button>
          </el-radio-group>
        </div>
        <el-table :data="currentRows" stripe style="width: 100%">
          <el-table-column prop="username" label="用户名" min-width="120" />
          <el-table-column prop="role" label="角色" width="100">
            <template #default="{ row }">
              <el-tag :type="row.role === '管理员' ? 'warning' : 'info'" size="small">{{ row.role }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="loginAt" label="登录时间" min-width="180" />
          <el-table-column prop="ip" label="IP" width="140" />
          <el-table-column prop="client" label="客户端" min-width="160" />
        </el-table>
      </el-card>
    </main>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import AppHeader from '@/components/layout/AppHeader.vue'

const range = ref('hour')

/** 演示：近一小时 5 条 */
const hourRows = [
  { username: 'zhangsan', role: '用户', loginAt: '2025-03-22 14:52:03', ip: '192.168.1.101', client: 'Chrome / Windows' },
  { username: 'demo_user', role: '用户', loginAt: '2025-03-22 14:38:17', ip: '192.168.1.108', client: 'Edge / Windows' },
  { username: 'admin', role: '管理员', loginAt: '2025-03-22 14:21:44', ip: '10.0.0.12', client: 'Chrome / macOS' },
  { username: 'liu_inspect', role: '用户', loginAt: '2025-03-22 13:55:09', ip: '192.168.1.115', client: 'Firefox / Windows' },
  { username: 'guest01', role: '用户', loginAt: '2025-03-22 13:12:51', ip: '192.168.1.200', client: 'Safari / iOS' },
]

/** 演示：近一天 5 条（与一小时不同以体现切换） */
const dayRows = [
  { username: 'admin', role: '管理员', loginAt: '2025-03-22 09:30:00', ip: '10.0.0.12', client: 'Chrome / macOS' },
  { username: 'team_5d', role: '用户', loginAt: '2025-03-22 08:15:22', ip: '192.168.1.88', client: 'Chrome / Windows' },
  { username: 'zhangsan', role: '用户', loginAt: '2025-03-21 22:40:11', ip: '192.168.1.101', client: 'Chrome / Windows' },
  { username: 'external_view', role: '用户', loginAt: '2025-03-21 18:03:55', ip: '203.0.113.45', client: 'Edge / Windows' },
  { username: 'demo_user', role: '用户', loginAt: '2025-03-21 11:20:08', ip: '192.168.1.108', client: 'Edge / Windows' },
]

const currentRows = computed(() => (range.value === 'hour' ? hourRows : dayRows))
</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 1000px;
  margin: 0 auto;
  padding: 16px 20px 40px;
}
.h2 {
  margin: 0 0 8px;
  color: #082f49;
  font-size: 1.25rem;
  font-weight: 700;
}
.sub {
  margin: 0 0 16px;
  color: #475569;
  font-size: 0.9rem;
}
.card {
  background: rgba(255, 255, 255, 0.94) !important;
}
.toolbar {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
.label {
  color: #475569;
  font-size: 0.9rem;
  font-weight: 600;
}
</style>
