<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <h2 class="h2">历史记录</h2>
      <p class="sub">展示您上传的图片、视频及批量任务产生的识别记录（本地演示数据可持久化）。</p>
      <el-card class="card" shadow="never">
        <el-table :data="history.records" stripe style="width: 100%" empty-text="暂无记录">
          <el-table-column prop="fileName" label="文件名" min-width="200" />
          <el-table-column prop="fileType" label="类型" width="100">
            <template #default="{ row }">
              <el-tag size="small" type="info">{{ row.fileType === 'video' ? '视频' : '图片' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="source" label="来源" width="120" />
          <el-table-column prop="targetCount" label="检测目标数" width="120" align="center" />
          <el-table-column prop="status" label="状态" width="100">
            <template #default="{ row }">
              <el-tag :type="row.status === '已识别' ? 'success' : 'warning'" size="small">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="createdAt" label="时间" min-width="170" />
        </el-table>
      </el-card>
    </main>
  </div>
</template>

<script setup>
import AppHeader from '@/components/layout/AppHeader.vue'
import { useHistoryStore } from '@/stores/history'

const history = useHistoryStore()
</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 1100px;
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
</style>
