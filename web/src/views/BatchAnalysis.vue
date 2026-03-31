<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <div class="toolbar">
        <h2>批量上传并识别</h2>
        <el-tag v-if="demoMode.mode === 'preset'" type="success" effect="dark">预置模式：本地模拟批量推理</el-tag>
        <el-tag v-else type="warning" effect="dark">真实模式：将依次请求后端 /api/detect</el-tag>
      </div>

      <el-card class="panel" shadow="never">
        <template #header>选择多个文件</template>
        <el-upload
          drag
          multiple
          :auto-upload="false"
          :show-file-list="false"
          accept=".jpg,.jpeg,.png,.mp4,.mov"
          :on-change="onFileChange"
        >
          <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
          <div class="el-upload__text">拖拽或点击，支持多选 · JPG / PNG / MP4 / MOV</div>
        </el-upload>
        <el-button class="mt" type="primary" :loading="batchRunning" :disabled="!queue.length" @click="runBatch">
          开始批量识别（{{ queue.length }} 个文件）
        </el-button>
      </el-card>

      <el-card v-if="queue.length" class="panel mt" shadow="never">
        <template #header>任务队列</template>
        <el-table :data="queue" size="small">
          <el-table-column prop="name" label="文件名" min-width="200" />
          <el-table-column prop="type" label="类型" width="90">
            <template #default="{ row }">{{ row.type === 'video' ? '视频' : '图片' }}</template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="110">
            <template #default="{ row }">
              <el-tag :type="tagType(row.status)" size="small">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="targets" label="检测数" width="90" align="center" />
        </el-table>
      </el-card>
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import AppHeader from '@/components/layout/AppHeader.vue'
import { useDemoModeStore } from '@/stores/demoMode'
import { useHistoryStore } from '@/stores/history'
import { generateDetections } from '@/utils/mockData'
import request from '@/utils/request'

const demoMode = useDemoModeStore()
const history = useHistoryStore()

const ALLOW = ['image/jpeg', 'image/png', 'video/mp4', 'video/quicktime']
const queue = ref([])
const batchRunning = ref(false)

function tagType(s) {
  if (s === '完成') return 'success'
  if (s === '失败') return 'danger'
  if (s === '处理中') return 'warning'
  return 'info'
}

function onFileChange(uploadFile) {
  const raw = uploadFile.raw
  if (!raw) return
  const ok = ALLOW.includes(raw.type) || /\.(jpe?g|png|mp4|mov)$/i.test(raw.name)
  if (!ok) {
    ElMessage.warning(`已跳过不支持的文件：${raw.name}`)
    return
  }
  const type = raw.type.startsWith('video') ? 'video' : 'image'
  if (queue.value.some((q) => q.name === raw.name && q.size === raw.size)) return
  queue.value.push({
    name: raw.name,
    size: raw.size,
    type,
    raw,
    status: '待处理',
    targets: '—',
  })
}

async function runBatch() {
  batchRunning.value = true
  for (const item of queue.value) {
    if (item.status === '完成') continue
    item.status = '处理中'
    try {
      let n = 0
      if (demoMode.mode === 'real') {
        const fd = new FormData()
        fd.append('file', item.raw)
        const res = await request.post('/detect', fd, {
          headers: { 'Content-Type': 'multipart/form-data' },
        })
        n = (res.detections && res.detections.length) || 0
      } else {
        await new Promise((r) => setTimeout(r, 400 + Math.random() * 400))
        n = generateDetections(Math.floor(Math.random() * 10) + 6).length
      }
      item.status = '完成'
      item.targets = n
      history.addRecord({
        fileName: item.name,
        fileType: item.type,
        targetCount: n,
        status: '已识别',
        source: '批量识别',
      })
    } catch (e) {
      console.error(e)
      item.status = '失败'
      ElMessage.error(`${item.name} 处理失败，已跳过`)
    }
  }
  batchRunning.value = false
  ElMessage.success('批量识别流程结束')
}
</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 960px;
  margin: 0 auto;
  padding: 16px 20px 40px;
}
.toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
  h2 {
    margin: 0;
    flex: 1;
    color: #082f49;
    font-size: 1.25rem;
    font-weight: 700;
  }
}
.panel {
  background: rgba(255, 255, 255, 0.94) !important;
}
.mt {
  margin-top: 16px;
}
</style>
