<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <div class="toolbar">
        <h2>离线智能分析</h2>
        <div class="actions">
          <div v-if="activeItem" class="filter-bar" style="margin-right: 15px;">
            <span style="font-size: 14px; font-weight: 600; margin-right: 8px; color: #334155;">显示类别：</span>
            <el-select v-model="filterClasses" multiple placeholder="全部类别" clearable style="width: 250px;" size="small">
              <el-option v-for="cat in categoriesList" :key="cat" :label="cat" :value="cat" />
            </el-select>
          </div>

          <el-button v-if="demoMode.mode === 'preset'" type="success" :loading="presetLoading" @click="loadPreset">
            加载示例结果
          </el-button>
          <el-tag v-if="activeItem?.savedPath" type="info" effect="dark">
            服务端保存路径：{{ activeItem.savedPath }}
          </el-tag>
        </div>
      </div>

      <el-card class="panel compare-card" shadow="never">
        <template #header>对比视图</template>
        <el-skeleton v-if="processing && !activeItem" :rows="6" animated />
        <div v-else-if="activeItem" class="compare">
          <div ref="rawHalfRef" class="half">
            <div class="label">原始</div>
            <div class="tools">
              <el-button size="small" text circle @click="openPreview('raw')"><el-icon><ZoomIn /></el-icon></el-button>
              <el-button size="small" text circle @click="fullscreenHalf('raw')"><el-icon><FullScreen /></el-icon></el-button>
            </div>
            <div class="media-wrap">
              <DetectionOverlay
                :key="`raw-${activeItem.name}`"
                class="overlay-fill"
                :url="activeItem.previewUrl"
                :kind="activeItem.type"
                :detections="[]"
                :frames="[]"
              />
            </div>
          </div>
          <div ref="resultHalfRef" class="half">
            <div class="label">检测结果</div>
            <div class="tools">
              <el-button size="small" text circle @click="openPreview('result')"><el-icon><ZoomIn /></el-icon></el-button>
              <el-button size="small" text circle @click="fullscreenHalf('result')"><el-icon><FullScreen /></el-icon></el-button>
            </div>
            <div class="media-wrap">
              <DetectionOverlay
                :key="activeItem.name"
                class="overlay-fill"
                :url="activeItem.previewUrl"
                :kind="activeItem.type"
                :detections="detections"
                :displayClasses="filterClasses"
                :frames="activeItem.frames || []"
              />
            </div>
          </div>
        </div>
        <el-empty v-else description="请上传文件后开始检测，或使用下方「加载示例结果」体验叠加效果" />
        <el-dialog v-model="previewVisible" :title="previewTitle" width="85%" top="5vh" append-to-body>
          <DetectionOverlay
            v-if="previewUseOverlay"
            :key="previewUrl"
            :url="previewUrl"
            :kind="previewKind"
            :detections="detections"
            :displayClasses="filterClasses"
            :frames="activeItem?.frames || []"
            class="preview-overlay"
          />
          <video
            v-else-if="previewKind === 'video'"
            :src="previewUrl"
            class="preview-media"
            controls
            autoplay
            muted
            loop
            playsinline
          />
          <img v-else :src="previewUrl" class="preview-media" alt="" />
        </el-dialog>
      </el-card>

      <el-row :gutter="16" class="bottom-row">
        <el-col :xs="24" :lg="9" class="col">
          <el-card class="panel" shadow="never">
            <template #header>文件上传</template>
            <el-upload
              drag
              multiple
              :auto-upload="false"
              :show-file-list="false"
              accept=".jpg,.jpeg,.png,.mp4,.mov"
              :on-change="onFileChange"
            >
              <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
              <div class="el-upload__text">拖拽或点击上传，支持单个或多个 JPG/PNG/MP4/MOV</div>
            </el-upload>
            <el-alert v-if="fileError" :title="fileError" type="warning" class="mt" show-icon />
            <el-button
              class="mt w-full"
              type="primary"
              :loading="processing"
              :disabled="!queue.length && demoMode.mode === 'real'"
              @click="runDetect"
            >
              {{ demoMode.mode === 'real' ? `开始检测（${queue.length} 个）` : `开始处理（${queue.length || 1} 个）` }}
            </el-button>
            <el-progress v-if="processing" :percentage="progress" :stroke-width="10" class="mt" striped striped-flow />
          </el-card>
        </el-col>

        <el-col :xs="24" :lg="15" class="col">
          <el-card v-if="queue.length" class="panel queue-card" shadow="never">
            <template #header>任务队列（点击行切换预览）</template>
            <div v-if="exporting" class="export-progress-box">
              <div class="export-progress-head">
                <span>正在导出：{{ exportTargetName }}</span>
                <span>{{ exportProgress }}%</span>
              </div>
              <el-progress :percentage="exportProgress" :stroke-width="8" striped striped-flow />
              <div class="export-progress-text">{{ exportProgressText }}</div>
            </div>
            <el-table :data="queue" size="small" highlight-current-row @current-change="onCurrentChange">
              <el-table-column prop="name" label="文件名" min-width="200" />
              <el-table-column prop="type" label="类型" width="80">
                <template #default="{ row }">{{ row.type === 'video' ? '视频' : '图片' }}</template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="100">
                <template #default="{ row }">
                  <el-tag :type="tagType(row.status)" size="small">{{ row.status }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="100" align="center">
                <template #default="{ row }">
                  <el-button
                    size="small"
                    type="primary"
                    text
                    :loading="exporting && exportingRowKey === `${row.name}-${row.size}`"
                    :disabled="!row.detections?.length || (exporting && exportingRowKey !== `${row.name}-${row.size}`)"
                    @click.stop="exportRowResult(row)"
                  >
                    {{ exporting && exportingRowKey === `${row.name}-${row.size}` ? '导出中' : '导出' }}
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
          <el-card v-else class="panel queue-card queue-placeholder" shadow="never">
            <template #header>任务队列</template>
            <p class="queue-hint">上传文件后将在此显示队列，可点击行切换对比视图。</p>
          </el-card>
        </el-col>
      </el-row>
    </main>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted } from 'vue'
import { UploadFilled, ZoomIn, FullScreen } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import AppHeader from '@/components/layout/AppHeader.vue'
import DetectionOverlay from '@/components/offline/DetectionOverlay.vue'
import { useDemoModeStore } from '@/stores/demoMode'
import { useTaskStore } from '@/stores/tasks'
import {
  CATEGORIES,
  generateDetections,
  countByCategory,
  getPresetOfflineResult,
} from '@/utils/mockData'
import request from '@/utils/request'

const demoMode = useDemoModeStore()
const taskStore = useTaskStore()
const categoriesList = ref(['person', 'bicycle', 'car', 'freight_vehicle', 'tricycle', 'bus', 'motor'])

const fileError = ref('')
const queue = ref([])
const activeIndex = ref(-1)
const detections = ref([])
const filterClasses = ref([])
const categoryCount = ref({})
const resultTimestamp = ref('')
const resultInferenceMs = ref(0)
const resultSourceFile = ref('preset')
const processing = ref(false)
const progress = ref(0)
const presetLoading = ref(false)
const rawHalfRef = ref(null)
const resultHalfRef = ref(null)
const previewVisible = ref(false)
const previewTitle = ref('')
const previewUrl = ref('')
const previewKind = ref('image')
const previewUseOverlay = ref(false)
const exporting = ref(false)
const exportTargetName = ref('')
const exportProgress = ref(0)
const exportProgressText = ref('')
const exportingRowKey = ref('')

function onBeforeUnload() {
  try {
    navigator.sendBeacon('/api/realtime/stop?cleanup=1', new Blob([], { type: 'text/plain' }))
  } catch (e) {
    // 关闭阶段静默处理
  }
}

onMounted(() => {
  window.addEventListener('beforeunload', onBeforeUnload)
})

onUnmounted(() => {
  window.removeEventListener('beforeunload', onBeforeUnload)
})

const ALLOW = ['image/jpeg', 'image/png', 'video/mp4', 'video/quicktime']

const activeItem = computed(() => queue.value[activeIndex.value] || null)

function tagType(s) {
  if (s === '完成') return 'success'
  if (s === '失败') return 'danger'
  if (s === '处理中') return 'warning'
  return 'info'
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
  if (queue.value.some((q) => q.name === raw.name && q.size === raw.size)) return
  queue.value.push({
    name: raw.name,
    size: raw.size,
    type: raw.type.startsWith('video') ? 'video' : 'image',
    raw,
    previewUrl: URL.createObjectURL(raw),
    status: '待处理',
    targets: '—',
    detections: [],
    categoryCount: {},
    savedPath: '',
    artifacts: {},
    timestamp: '',
    inferenceMs: 0,
  })
  if (activeIndex.value === -1) {
    activeIndex.value = 0
  }
}

async function runDetect() {
  if (demoMode.mode === 'real') {
    if (!queue.value.length) {
      ElMessage.warning('请先选择文件（可单个或多个）')
      return
    }
    await runQueue()
  } else {
    if (!queue.value.length) {
      await runPresetWithNoFile()
      return
    }
    await runQueue()
  }
}

async function runPresetWithNoFile() {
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
  resultTimestamp.value = new Date().toISOString()
  resultInferenceMs.value = 880
  resultSourceFile.value = 'preset-demo'
  ElMessage.info('已生成示例检测结果。上传文件后可查看叠加效果。')
  processing.value = false
}

async function runQueue() {
  processing.value = true
  progress.value = 0

  for (let i = 0; i < queue.value.length; i += 1) {
    const item = queue.value[i]
    if (item.status === '完成') continue
    item.status = '处理中'
    activeIndex.value = i
    try {
      let result
      if (demoMode.mode === 'real') {
        result = await runRealItem(item)
      } else {
        result = await runPresetItem(item)
      }
      item.detections = result.detections
      item.categoryCount = result.categoryCount
      item.savedPath = result.savedPath || ''
      item.artifacts = result.artifacts || {}
      item.frames = result.frames || []
      item.timestamp = result.timestamp || new Date().toISOString()
      item.inferenceMs = result.inferenceMs || 0
      item.targets = result.detections.length
      item.status = '完成'
      detections.value = item.detections
      categoryCount.value = item.categoryCount
      resultTimestamp.value = item.timestamp
      resultInferenceMs.value = item.inferenceMs
      resultSourceFile.value = item.name
      taskStore.addTask({
        type: '离线分析',
        fileName: item.name,
        fileType: item.type,
        categoryCount: item.categoryCount,
        detections: item.detections,
        originalImage: result.uploadUrl, // 使用后端返回的永久URL
        processedImage: item.artifacts?.annotated_image || item.artifacts?.annotated_video || '',
        frames: item.frames || []
      });
    }     catch (e) {
      console.error(e)
      item.status = '失败'
      item.targets = 0
      ElMessage.error(`${item.name} 处理失败: ${e.message || String(e)}`)
    }
  }
  progress.value = 100
  processing.value = false
  ElMessage.success('识别流程结束')
}

async function runRealItem(item) {
  const fd = new FormData()
  fd.append('file', item.raw)
  const res = await request.post('/detect', fd, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: (e) => {
      if (e.total) progress.value = Math.min(95, Math.round((e.loaded / e.total) * 95))
    },
  })
  return {
    detections: res.detections || [],
    categoryCount: res.categoryCount || countByCategory(res.detections || []),
    savedPath: res.saved_path || '',
    timestamp: res.timestamp || new Date().toISOString(),
    inferenceMs: Number(res.inference_ms || 0),
    artifacts: res.artifacts || {},
    frames: res.frames || [],
    uploadUrl: res.saved_name ? `/api/uploads/${res.saved_name}` : '' 
  }
}

async function runPresetItem() {
  await new Promise((r) => setTimeout(r, 300 + Math.random() * 300))
  const n = Math.floor(Math.random() * 8) + 8
  const dets = generateDetections(n)
  return {
    detections: dets,
    categoryCount: countByCategory(dets),
    savedPath: '',
    timestamp: new Date().toISOString(),
    inferenceMs: Math.floor(350 + Math.random() * 450),
    artifacts: {},
  }
}

async function loadPreset() {
  presetLoading.value = true
  await new Promise((r) => setTimeout(r, 600))
  const preset = getPresetOfflineResult()
  detections.value = preset.detections
  categoryCount.value = preset.categoryCount
  resultTimestamp.value = new Date().toISOString()
  resultInferenceMs.value = 900
  resultSourceFile.value = 'preset-demo'
  presetLoading.value = false
  ElMessage.success('已加载示例检测结果，可上传媒体查看叠加')
}

function onCurrentChange(row) {
  if (!row) return
  const idx = queue.value.findIndex((q) => q.name === row.name && q.size === row.size)
  if (idx === -1) return
  activeIndex.value = idx
  detections.value = row.detections || []
  categoryCount.value = row.categoryCount || {}
  resultTimestamp.value = row.timestamp || ''
  resultInferenceMs.value = Number(row.inferenceMs || 0)
  resultSourceFile.value = row.name || 'unknown'
}

async function downloadArtifact(url, fallbackName = 'artifact') {
  if (!url) return false
  try {
    const res = await fetch(url, { credentials: 'same-origin' })
    if (!res.ok) return false
    const blob = await res.blob()
    const objectUrl = URL.createObjectURL(blob)
    const a = document.createElement('a')
    const cleanUrl = String(url).split('?')[0]
    const nameFromUrl = cleanUrl.split('/').pop() || ''
    a.href = objectUrl
    a.download = nameFromUrl || `${fallbackName}-${Date.now()}`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(objectUrl)
    return true
  } catch (e) {
    console.error(e)
    return false
  }
}

function exportPayloadFromResult({ sourceFile, timestamp, inferenceMs, detections: dets, categoryCount: counts }) {
  return {
    sourceFile,
    mode: demoMode.mode,
    timestamp,
    inferenceMs,
    detections: (dets || []).map((d) => ({
      label: d.label,
      confidence: d.confidence,
      box: d.box,
    })),
    categoryCount: counts || {},
  }
}

function triggerDownload(payload, namePrefix) {
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `${namePrefix}-${Date.now()}.json`
  a.click()
  URL.revokeObjectURL(a.href)
}

async function exportRowResult(row) {
  exporting.value = true
  exportTargetName.value = row.name || 'unknown'
  exportProgress.value = 0
  exportProgressText.value = '正在准备导出任务...'
  exportingRowKey.value = `${row.name}-${row.size}`
  try {
    const tasks = []
    // 第 1 步：JSON（视频优先逐帧JSON，图片为汇总JSON）
    tasks.push(['json', 'JSON结果'])
    if (row.artifacts?.annotated_video) tasks.push([row.artifacts.annotated_video, '检测视频'])
    if (row.artifacts?.frames_zip) tasks.push([row.artifacts.frames_zip, '逐帧压缩包'])
    if (row.artifacts?.annotated_image) tasks.push([row.artifacts.annotated_image, '检测图片'])

    const totalSteps = tasks.length
    let finishedSteps = 0
    let okCount = 0
    let jsonOk = false

    for (const [url, name] of tasks) {
      exportProgressText.value = `正在导出：${name}`
      let ok = false

      if (url === 'json') {
        if (row.type === 'video' && row.artifacts?.frame_json) {
          ok = await downloadArtifact(row.artifacts.frame_json, 'frame_detections.json')
        } else {
          const payload = exportPayloadFromResult({
            sourceFile: row.name || 'unknown',
            timestamp: row.timestamp || new Date().toISOString(),
            inferenceMs: Number(row.inferenceMs || 0),
            detections: row.detections || [],
            categoryCount: row.categoryCount || {},
          })
          triggerDownload(payload, 'offline-item')
          ok = true
        }
        jsonOk = ok
      } else {
        ok = await downloadArtifact(url, name)
      }

      finishedSteps += 1
      exportProgress.value = Math.round((finishedSteps / totalSteps) * 100)
      if (ok) okCount += 1
    }

    exportProgressText.value = '导出完成'
    if (totalSteps === 1) {
      ElMessage.success(`已导出 ${row.name}（仅 JSON）`)
      return
    }
    if (okCount === totalSteps) {
      ElMessage.success(`已导出 ${row.name}（JSON + ${okCount - 1} 个文件）`)
      return
    }
    const attachTotal = totalSteps - 1
    const attachOk = Math.max(0, okCount - (jsonOk ? 1 : 0))
    ElMessage.warning(`已导出 ${row.name}（JSON ${jsonOk ? '成功' : '失败'}，附件成功 ${attachOk}/${attachTotal}）`)
  } finally {
    setTimeout(() => {
      exporting.value = false
      exportTargetName.value = ''
      exportProgress.value = 0
      exportProgressText.value = ''
      exportingRowKey.value = ''
    }, 600)
  }
}

function openPreview(which) {
  if (!activeItem.value) return;
  const item = activeItem.value;
  if (which === 'raw') {
    previewTitle.value = '原始画面 - 放大预览';
    previewUrl.value = item.previewUrl;
    previewKind.value = item.type;
    previewUseOverlay.value = false;
  } else {
    // 优先使用后端返回的带标注的视频/图片 URL
    const resultUrl = item.artifacts?.annotated_video || item.artifacts?.annotated_image;
    if (!resultUrl) {
      ElMessage.warning('检测结果的URL无效，将回退到原始画面预览。');
      // 作为兜底，如果结果URL不存在，仍然显示原始画面但带框
      previewUrl.value = item.previewUrl;
    } else {
      previewUrl.value = resultUrl;
    }
    previewTitle.value = '检测结果 - 放大预览';
    previewUseOverlay.value = true;
    previewKind.value = item.type;
  }
  previewVisible.value = true;
}

async function fullscreenHalf(which) {
  const el = which === 'raw' ? rawHalfRef.value : resultHalfRef.value
  if (!el || !el.requestFullscreen) return
  try {
    await el.requestFullscreen()
  } catch (e) {
    ElMessage.warning('当前浏览器不支持全屏或已被拦截')
  }
}

</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 1400px;
  margin: 0 auto;
  padding: 16px 20px 40px;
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
  min-height: 120px;
}
.compare-card :deep(.el-card__body) {
  padding: 12px 14px 16px;
}
.bottom-row {
  margin-top: 16px;
}
.queue-card :deep(.el-card__body) {
  padding: 8px 12px 12px;
}
.export-progress-box {
  margin: 0 0 10px;
  padding: 10px 12px;
  border: 1px solid rgba(14, 165, 233, 0.25);
  background: rgba(240, 249, 255, 0.7);
  border-radius: 8px;
}
.export-progress-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 13px;
  color: #0c4a6e;
  margin-bottom: 6px;
}
.export-progress-text {
  margin-top: 6px;
  font-size: 12px;
  color: #0369a1;
}
.queue-placeholder .queue-hint {
  margin: 0;
  padding: 12px 4px;
  font-size: 13px;
  color: #94a3b8;
  line-height: 1.6;
}
.mt {
  margin-top: 12px;
}
.mt :deep(.el-table) {
  cursor: pointer;
}
.w-full {
  width: 100%;
}
.compare {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
  align-items: stretch;
}
.half {
  position: relative;
  display: flex;
  flex-direction: column;
  min-height: min(64vh, 820px);
}
.tools {
  position: absolute;
  z-index: 5;
  right: 8px;
  top: 8px;
  display: flex;
  gap: 4px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid rgba(14, 165, 233, 0.35);
  border-radius: 8px;
  padding: 2px 4px;
}
.label {
  position: absolute;
  z-index: 4;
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
.media-wrap {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: min(60vh, 780px);
  background: #f1f5f9;
  border-radius: 10px;
  border: 1px solid rgba(14, 165, 233, 0.3);
  overflow: hidden;
}
.media {
  width: 100%;
  height: 100%;
  max-height: min(72vh, 900px);
  object-fit: contain;
  display: block;
}
.preview-media {
  width: 100%;
  max-height: 75vh;
  object-fit: contain;
  background: #000;
  border-radius: 8px;
}
.preview-overlay {
  width: 100%;
  max-height: 75vh;
}
@media (max-width: 992px) {
  .compare {
    grid-template-columns: 1fr;
  }
  .half {
    min-height: min(42vh, 520px);
  }
  .media-wrap {
    min-height: min(40vh, 480px);
  }
}
</style>
