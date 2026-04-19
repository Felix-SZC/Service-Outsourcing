<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <header class="page-head">
        <h2 class="title">实时监控预警</h2>
        <p class="subtitle">原始流与检测输出双路对照，下方为运行状态与控制参数。</p>
      </header>

      <section class="overview" aria-label="运行摘要">
        <div class="ov-card">
          <div class="ov-k">输入源</div>
          <div class="ov-v ellipsis">{{ source || '未设置' }}</div>
          <div class="ov-tip">RTSP / 本地文件</div>
        </div>
        <div class="ov-card">
          <div class="ov-k">处理策略</div>
          <div class="ov-v">每 {{ detectEvery }} 帧检测</div>
          <div class="ov-tip">阈值 {{ threshold.toFixed(2) }}</div>
        </div>
        <div class="ov-card">
          <div class="ov-k">运行状态</div>
          <div class="ov-v" :class="running ? 'ok' : 'idle'">{{ running ? '运行中' : '待机' }}</div>
          <div class="ov-tip">源FPS {{ hasSource ? (status.sourceFps || '--') : '--' }} / 推理FPS {{ hasSource ? (status.inferFps || '--') : '--' }}</div>
        </div>
      </section>

      <section class="video-section" aria-label="双路视频">
        <div v-if="hasSource" class="dual">
          <StreamPanel
            label="原始流"
            variant="raw"
            large
            :running="running"
            :video-src="rawVideoSrc"
            :rtsp-url="source"
          />
          <StreamPanel
            label="检测输出"
            variant="result"
            large
            :running="running"
            :video-src="resultVideoSrc"
            :rtsp-url="source"
          />
        </div>
        <div v-else class="empty-video">
          <el-empty description="等待用户上传视频源或填写 RTSP/本地视频路径后开始检测" />
        </div>
      </section>

      <section class="side-section" aria-label="状态与控制">
        <el-row :gutter="14">
          <el-col :xs="24" :lg="12">
            <el-card class="side-card" shadow="never">
              <template #header>系统状态</template>
              <StatusBoard compact :status="statusForDisplay" />
            </el-card>
          </el-col>
          <el-col :xs="24" :lg="12">
            <el-card class="side-card" shadow="never">
              <template #header>控制面板</template>
              
              <div class="filter-bar" style="margin-bottom: 15px; display: flex; align-items: center;">
                <span style="font-size: 14px; font-weight: 600; margin-right: 12px; color: #334155;">指定显示类别：</span>
                <el-select v-model="filterClasses" multiple placeholder="全部类别" clearable style="width: 100%;">
                  <el-option v-for="cat in categoriesList" :key="cat" :label="cat" :value="cat" />
                </el-select>
              </div>

              <ControlBar
                v-model:threshold="threshold"
                v-model:source="source"
                v-model:detect-every="detectEvery"
                :running="running"
                @toggle="toggle"
                @select-file="onSelectFile"
              />
              <p class="hint">
                可直接点「选择视频」上传本地文件；也可在视频源中填写文件名、本地路径或 <code>rtsp://</code> 地址。
              </p>
            </el-card>
          </el-col>
        </el-row>
      </section>
    </main>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import AppHeader from '@/components/layout/AppHeader.vue'
import StreamPanel from '@/components/realtime/StreamPanel.vue'
import StatusBoard from '@/components/realtime/StatusBoard.vue'
import ControlBar from '@/components/realtime/ControlBar.vue'
import { useTaskStore } from '@/stores/tasks'
import { CATEGORIES } from '@/utils/mockData'
import request from '@/utils/request'

const taskStore = useTaskStore()
const running = ref(false)
const threshold = ref(0.3)
const source = ref('')
const detectEvery = ref(3)
const filterClasses = ref([])
const categoriesList = ref(['person', 'bicycle', 'car', 'freight_vehicle', 'tricycle', 'bus', 'motor'])
const status = ref({ cpu: 38, mem: 52, temp: 46, fps: 0, outputFps: 0, sourceFps: 0, inferFps: 0 })
const rawVideoSrc = ref('')
const resultVideoSrc = ref('')
const selectedFile = ref(null)
const hasSource = computed(() => Boolean(String(source.value || '').trim()))
const statusForDisplay = computed(() => {
  if (hasSource.value) return status.value
  return {
    ...status.value,
    fps: 0,
    outputFps: 0,
    sourceFps: 0,
    inferFps: 0,
  }
})

let pollTimer
let configTimer
const backendReady = ref(false)
function withTs(url, fallback) {
  const base = url || fallback
  if (!base) return ''
  return `${base}${base.includes('?') ? '&' : '?'}t=${Date.now()}`
}

function stopPolling() {
  clearInterval(pollTimer)
}

let framePolling = false
// 题目要求 >=25FPS：前端轮询目标默认 30FPS，并强制不低于 25FPS
const FRAME_POLL_FPS = Math.max(25, Number(import.meta.env.VITE_REALTIME_POLL_FPS || 30))
const FRAME_POLL_INTERVAL_MS = Math.max(1000 / FRAME_POLL_FPS, 1000 / 60)

async function pollFramesLoop() {
  framePolling = true
  while (framePolling) {
    const loopStart = performance.now()
    try {
      const res = await request.get('/realtime/sync_frames')
      if (res.ok) {
        if (res.raw) rawVideoSrc.value = res.raw
        if (res.result) resultVideoSrc.value = res.result
      }
    } catch (e) {
      // 忽略网络错误，继续轮询
    }
    // 动态补偿请求耗时，尽量贴近目标 FPS（默认 30）
    const elapsed = performance.now() - loopStart
    const waitMs = Math.max(0, FRAME_POLL_INTERVAL_MS - elapsed)
    await new Promise(r => setTimeout(r, waitMs))
  }
}

function stopFramePolling() {
  framePolling = false
}

async function pollRealtimeStatus() {
  try {
    const res = await request.get('/realtime/status')
    const s = res.state || {}
    status.value = {
      cpu: Number(s.cpu || 0),
      mem: Number(s.mem || 0),
      temp: Number(s.temp || 0),
      fps: Number(s.output_fps || s.fps || 0),
      outputFps: Number(s.output_fps || s.fps || 0),
      sourceFps: Number(s.source_fps || 0),
      inferFps: Number(s.infer_fps || s.fps || 0),
    }
    if (!resultVideoSrc.value) {
      resultVideoSrc.value = withTs(s.result_url, '/api/realtime/result.mp4')
    }
    running.value = Boolean(s.running)
    if (!s.running) {
      stopPolling()
      stopFramePolling()
    }
  } catch (e) {
    stopPolling()
    stopFramePolling()
    running.value = false
    ElMessage.error('后端不可用，实时监测已停止')
  }
}

async function startRealtime() {
  if (!selectedFile.value && !hasSource.value) {
    ElMessage.warning('请先上传视频文件，或填写 RTSP/本地视频路径')
    return
  }
  let res
  if (selectedFile.value) {
    const fd = new FormData()
    fd.append('file', selectedFile.value)
    fd.append('threshold', String(threshold.value))
    fd.append('detect_every', String(detectEvery.value))
    fd.append('draw_classes', JSON.stringify(filterClasses.value))
    res = await request.post('/realtime/start', fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  } else {
    res = await request.post('/realtime/start', {
      source: source.value,
      threshold: threshold.value,
      detect_every: detectEvery.value,
      draw_classes: filterClasses.value,
    })
  }
  backendReady.value = true
  running.value = true
  stopPolling()
  stopFramePolling()
  // 同步优先：原始流与检测流都来自后端同一实时线程，避免时间轴漂移
  // 采用 Base64 轮询方式，彻底解决 MJPEG 流在浏览器中的缓冲慢放问题
  pollFramesLoop()
  pollTimer = setInterval(pollRealtimeStatus, 1200)
  await pollRealtimeStatus()
  ElMessage.success('实时检测已启动')
}

async function stopRealtime() {
  await request.post('/realtime/stop')
  running.value = false
  stopPolling()
  stopFramePolling()
  ElMessage.info({ message: '检测已停止', duration: 1000 })
  taskStore.addTask({ type: '实时监控' })
}

async function toggle() {
  if (!running.value) {
    try {
      await startRealtime()
      return
    } catch (e) {
      console.error(e)
      backendReady.value = false
      running.value = false
      ElMessage.error('后端不可用，无法启动实时监测')
      return
    }
  }
  if (backendReady.value) {
    try {
      await stopRealtime()
    } catch (e) {
      console.error(e)
      running.value = false
      stopPolling()
      stopFramePolling()
    }
  } else {
    running.value = false
    stopFramePolling()
    ElMessage.error('后端不可用，无法执行本机回退')
  }
}

async function initBackendStatus() {
  try {
    const res = await request.get('/realtime/status')
    backendReady.value = Boolean(res.ok)
  } catch (e) {
    backendReady.value = false
  }
  if (!backendReady.value) {
    rawVideoSrc.value = ''
    resultVideoSrc.value = ''
  }
}

onUnmounted(() => {
  stopPolling()
  stopFramePolling()
  clearTimeout(configTimer)
  window.removeEventListener('beforeunload', onBeforeUnload)
})

initBackendStatus()

function onBeforeUnload() {
  if (!running.value || !backendReady.value) return
  try {
    navigator.sendBeacon('/api/realtime/stop?cleanup=1', new Blob([], { type: 'text/plain' }))
  } catch (e) {
    // 静默
  }
}

onMounted(() => {
  window.addEventListener('beforeunload', onBeforeUnload)
})

function onSelectFile(file) {
  selectedFile.value = file
  source.value = file.name
  ElMessage.success(`已选择：${file.name}`)
}

async function pushRealtimeConfig() {
  if (!running.value || !backendReady.value) return
  try {
    await request.post('/realtime/config', {
      threshold: threshold.value,
      detect_every: detectEvery.value,
      draw_classes: filterClasses.value,
    })
  } catch (e) {
    console.error(e)
  }
}

watch([threshold, detectEvery, filterClasses], () => {
  clearTimeout(configTimer)
  configTimer = setTimeout(() => {
    pushRealtimeConfig()
  }, 220)
}, { deep: true })

</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 1600px;
  margin: 0 auto;
  padding: 12px 20px 40px;
}
.page-head {
  margin-bottom: 10px;
}
.title {
  margin: 0 0 4px;
  color: #082f49;
  font-size: 1.35rem;
  font-weight: 700;
}
.subtitle {
  margin: 0;
  color: #64748b;
  font-size: 13px;
  line-height: 1.5;
}
.overview {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 14px;
}
.ov-card {
  border-radius: 10px;
  border: 1px solid rgba(14, 165, 233, 0.22);
  background: linear-gradient(135deg, rgba(240, 249, 255, 0.92), rgba(224, 242, 254, 0.75));
  padding: 8px 12px;
  box-shadow: 0 4px 14px rgba(14, 116, 179, 0.06);
}
.ov-k {
  font-size: 11px;
  color: #64748b;
  margin-bottom: 2px;
}
.ov-v {
  color: #0c4a6e;
  font-size: 14px;
  font-weight: 700;
}
.ov-v.ok {
  color: #15803d;
}
.ov-v.idle {
  color: #64748b;
}
.ov-tip {
  margin-top: 2px;
  font-size: 11px;
  color: #0369a1;
}
.ellipsis {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.video-section {
  margin-bottom: 14px;
}
.empty-video {
  border-radius: 12px;
  border: 1px dashed rgba(14, 165, 233, 0.45);
  background: rgba(240, 249, 255, 0.7);
  padding: 18px 8px;
}
.dual {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}
.side-section {
  margin-top: 0;
}
.side-card {
  background: rgba(255, 255, 255, 0.94) !important;
  margin-bottom: 0;
}
.side-card :deep(.el-card__body) {
  padding-top: 12px;
}
.hint {
  margin: 10px 0 0;
  font-size: 12px;
  color: #64748b;
  line-height: 1.55;
}
code {
  color: #0369a1;
}
@media (max-width: 900px) {
  .overview {
    grid-template-columns: 1fr;
  }
  .dual {
    grid-template-columns: 1fr;
  }
}
</style>
