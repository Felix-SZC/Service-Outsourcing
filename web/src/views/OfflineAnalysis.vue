<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <div class="toolbar">
        <h2>离线智能分析</h2>
        <div class="actions">
          <el-button v-if="demoMode.mode === 'preset'" type="success" :loading="presetLoading" @click="loadPreset">
            一键演示（预置结果）
          </el-button>
          <el-tag v-if="lastSavedPath" type="info" effect="dark">服务端保存路径：{{ lastSavedPath }}</el-tag>
        </div>
      </div>

      <el-row :gutter="16">
        <el-col :xs="24" :lg="5" class="col">
          <el-card class="panel" shadow="never">
            <template #header>文件上传</template>
            <el-upload
              drag
              :auto-upload="false"
              :show-file-list="true"
              :limit="1"
              accept=".jpg,.jpeg,.png,.mp4,.mov"
              :on-change="onFileChange"
              :on-exceed="onExceed"
            >
              <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
              <div class="el-upload__text">拖拽或点击上传，支持 JPG/PNG/MP4/MOV</div>
            </el-upload>
            <el-alert v-if="fileError" :title="fileError" type="warning" class="mt" show-icon />
            <el-button
              class="mt w-full"
              type="primary"
              :loading="processing"
              :disabled="!file && demoMode.mode === 'real'"
              @click="runDetect"
            >
              {{ demoMode.mode === 'real' ? '开始检测（上传后端）' : '使用当前文件生成预置演示' }}
            </el-button>
            <el-progress v-if="processing" :percentage="progress" :stroke-width="10" class="mt" striped striped-flow />
          </el-card>
        </el-col>

        <el-col :xs="24" :lg="12" class="col">
          <el-card class="panel tall" shadow="never">
            <template #header>对比视图</template>
            <el-skeleton v-if="processing && !previewUrl" :rows="6" animated />
            <div v-else-if="previewUrl" class="compare">
              <div class="half">
                <div class="label">原始</div>
                <video v-if="kind === 'video'" :src="previewUrl" class="media" controls />
                <img v-else :src="previewUrl" class="media" alt="" />
              </div>
              <div class="half">
                <div class="label">检测结果</div>
                <DetectionOverlay :url="previewUrl" :kind="kind" :detections="detections" />
              </div>
            </div>
            <el-empty v-else description="请先上传文件或使用一键演示" />
          </el-card>
        </el-col>

        <el-col :xs="24" :lg="7" class="col">
          <el-card class="panel tall" shadow="never">
            <template #header>
              <span>统计与导出</span>
              <el-button size="small" class="fr" type="primary" text @click="exportJson">导出 JSON</el-button>
            </template>
            <OfflineCharts :category-count="categoryCount" :detections="detections" />
          </el-card>
        </el-col>
      </el-row>
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import AppHeader from '@/components/layout/AppHeader.vue'
import DetectionOverlay from '@/components/offline/DetectionOverlay.vue'
import OfflineCharts from '@/components/offline/OfflineCharts.vue'
import { useDemoModeStore } from '@/stores/demoMode'
import {
  generateDetections,
  countByCategory,
  getPresetOfflineResult,
} from '@/utils/mockData'
import request from '@/utils/request'
import { useHistoryStore } from '@/stores/history'

const demoMode = useDemoModeStore()
const history = useHistoryStore()

function recordOfflineHistory(fileName, isVideo, targetCount) {
  history.addRecord({
    fileName,
    fileType: isVideo ? 'video' : 'image',
    targetCount,
    status: '已识别',
    source: '离线分析',
  })
}

const file = ref(null)
const fileError = ref('')
const previewUrl = ref('')
const kind = ref('')
const detections = ref([])
const categoryCount = ref({})
const processing = ref(false)
const progress = ref(0)
const presetLoading = ref(false)
const lastSavedPath = ref('')

const ALLOW = ['image/jpeg', 'image/png', 'video/mp4', 'video/quicktime']

function onExceed() {
  ElMessage.warning('一次仅上传一个文件')
}

function onFileChange(uploadFile) {
  fileError.value = ''
  const raw = uploadFile.raw
  if (!raw) return
  const ok = ALLOW.includes(raw.type) || /\.(jpe?g|png|mp4|mov)$/i.test(raw.name)
  if (!ok) {
    fileError.value = '仅支持 JPG、PNG、MP4、MOV'
    return
  }
  file.value = raw
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value)
  previewUrl.value = URL.createObjectURL(raw)
  kind.value = raw.type.startsWith('video') ? 'video' : 'image'
}

async function runDetect() {
  if (demoMode.mode === 'real') {
    if (!file.value) {
      ElMessage.warning('请先选择文件')
      return
    }
    await runReal()
  } else {
    await runPresetWithFile()
  }
}

/** 预置模式：若已有文件则基于文件名生成随机种子；否则需先点一键演示 */
async function runPresetWithFile() {
  processing.value = true
  progress.value = 0
  const steps = [20, 45, 70, 100]
  for (const s of steps) {
    await new Promise((r) => setTimeout(r, 220))
    progress.value = s
  }
  const n = Math.floor(Math.random() * 8) + 8
  const dets = generateDetections(n)
  detections.value = dets
  categoryCount.value = countByCategory(dets)
  if (file.value) {
    recordOfflineHistory(file.value.name, kind.value === 'video', dets.length)
  }
  if (!previewUrl.value) {
    ElMessage.info('预置模式：也可先上传图片/视频再查看叠加效果')
  }
  processing.value = false
}

async function runReal() {
  processing.value = true
  progress.value = 0
  lastSavedPath.value = ''
  const fd = new FormData()
  fd.append('file', file.value)
  try {
    const res = await request.post('/detect', fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (e) => {
        if (e.total) progress.value = Math.min(90, Math.round((e.loaded / e.total) * 90))
      },
    })
    progress.value = 100
    detections.value = res.detections || []
    categoryCount.value = res.categoryCount || countByCategory(detections.value)
    lastSavedPath.value = res.saved_path || ''
    ElMessage.success('检测完成（后端模拟）')
    if (file.value) {
      recordOfflineHistory(
        file.value.name,
        file.value.type.startsWith('video'),
        detections.value.length
      )
    }
  } catch (e) {
    console.error(e)
    ElMessage.error('后端不可用，已切换为本地预置推理')
    const dets = generateDetections(12)
    detections.value = dets
    categoryCount.value = countByCategory(dets)
    if (file.value) {
      recordOfflineHistory(file.value.name, file.value.type.startsWith('video'), dets.length)
    }
  } finally {
    processing.value = false
  }
}

async function loadPreset() {
  presetLoading.value = true
  await new Promise((r) => setTimeout(r, 600))
  const preset = getPresetOfflineResult()
  detections.value = preset.detections
  categoryCount.value = preset.categoryCount
  presetLoading.value = false
  ElMessage.success('已加载预置检测结果，可上传媒体查看叠加')
}

function exportJson() {
  const payload = {
    exportAt: new Date().toISOString(),
    detections: detections.value,
    categoryCount: categoryCount.value,
  }
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `offline-detect-${Date.now()}.json`
  a.click()
  URL.revokeObjectURL(a.href)
  ElMessage.success('已导出')
}
</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 1600px;
  margin: 0 auto;
  padding: 16px 20px 32px;
}
.toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
  h2 {
    margin: 0;
    color: #082f49;
    font-size: 1.25rem;
    font-weight: 700;
  }
}
.actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.col {
  margin-bottom: 16px;
}
.panel {
  background: rgba(255, 255, 255, 0.94) !important;
  min-height: 200px;
}
.panel.tall {
  min-height: 520px;
}
.mt {
  margin-top: 12px;
}
.w-full {
  width: 100%;
}
.fr {
  float: right;
}
.compare {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.half {
  position: relative;
}
.label {
  position: absolute;
  z-index: 2;
  top: 8px;
  left: 8px;
  background: rgba(255, 255, 255, 0.92);
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  color: #0369a1;
  border: 1px solid rgba(14, 165, 233, 0.45);
}
.media {
  width: 100%;
  aspect-ratio: 16 / 9;
  object-fit: contain;
  background: #f1f5f9;
  border-radius: 10px;
  border: 1px solid rgba(14, 165, 233, 0.3);
}
@media (max-width: 992px) {
  .compare {
    grid-template-columns: 1fr;
  }
}
</style>
