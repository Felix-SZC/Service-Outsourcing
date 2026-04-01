<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <h2 class="title">实时监控预警</h2>
      <p class="subtitle">面向演示场景的端到端检测流程：视频输入、模型处理、结果输出与告警联动。</p>
      <div class="overview">
        <div class="ov-card">
          <div class="ov-k">输入源</div>
          <div class="ov-v ellipsis">{{ source || '未设置' }}</div>
          <div class="ov-tip">支持 RTSP / 本地视频文件</div>
        </div>
        <div class="ov-card">
          <div class="ov-k">处理策略</div>
          <div class="ov-v">每 {{ detectEvery }} 帧检测一次</div>
          <div class="ov-tip">置信度阈值 {{ threshold.toFixed(2) }}</div>
        </div>
        <div class="ov-card">
          <div class="ov-k">系统状态</div>
          <div class="ov-v" :class="running ? 'ok' : 'idle'">{{ running ? '运行中' : '待机中' }}</div>
          <div class="ov-tip">实时 FPS {{ status.fps }}</div>
        </div>
      </div>
      <div class="streams-wrap">
        <el-row :gutter="16" class="row-rel">
          <el-col :xs="24" :md="14">
            <div class="dual">
              <StreamPanel
                label="原始流"
                variant="raw"
                :running="running"
                :video-src="rawVideoSrc"
                :rtsp-url="source"
              />
              <StreamPanel
                label="检测输出"
                variant="result"
                :running="running"
                :video-src="resultVideoSrc"
                :rtsp-url="source"
              />
            </div>
            <AlertLogPanel :logs="logs" />
          </el-col>
          <el-col :xs="24" :md="10">
            <el-card class="side" shadow="never">
              <template #header>系统状态</template>
              <StatusBoard :status="status" />
            </el-card>
            <el-card class="side mt" shadow="never">
              <template #header>控制面板</template>
              <ControlBar
                v-model:threshold="threshold"
                v-model:source="source"
                v-model:detect-every="detectEvery"
                :running="running"
                :recording="recording"
                @toggle="toggle"
                @record="toggleRec"
                @select-file="onSelectFile"
              />
              <p class="hint">提示：可直接点“选择视频”上传本地文件；也支持 <code>demo.mp4</code>、绝对路径或 <code>rtsp://</code>。</p>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import AppHeader from '@/components/layout/AppHeader.vue'
import StreamPanel from '@/components/realtime/StreamPanel.vue'
import AlertLogPanel from '@/components/realtime/AlertLogPanel.vue'
import StatusBoard from '@/components/realtime/StatusBoard.vue'
import ControlBar from '@/components/realtime/ControlBar.vue'
import { generateLogLine, sampleSystemStatus } from '@/utils/mockData'
import request from '@/utils/request'

const running = ref(false)
const recording = ref(false)
const threshold = ref(0.7)
const source = ref('demo.mp4')
const detectEvery = ref(5)
const status = ref({ cpu: 38, mem: 52, temp: 46, fps: 24 })
const logs = ref([])
const rawVideoSrc = ref('/demo.mp4')
const resultVideoSrc = ref('/demo.mp4')
const selectedFile = ref(null)

let timer
let logTimer
let pollTimer
let configTimer
const backendReady = ref(false)
function withTs(url, fallback) {
  const base = url || fallback
  if (!base) return ''
  return `${base}${base.includes('?') ? '&' : '?'}t=${Date.now()}`
}

function pushLog() {
  const row = generateLogLine()
  const conf = row.confidence
  const level =
    conf < threshold.value ? 'alert' : row.level === 'warn' ? 'warn' : 'info'
  logs.value.unshift({
    id: `${row.t}-${Math.random()}`,
    time: new Date().toLocaleTimeString(),
    level,
    message: row.message,
  })
  if (logs.value.length > 80) logs.value.pop()
}

function tick() {
  status.value = sampleSystemStatus(status.value)
}

async function startMockMode(msg = '检测已开始（模拟）') {
  running.value = true
  ElMessage.success(msg)
  timer = setInterval(tick, 900)
  logTimer = setInterval(pushLog, 1400)
}

function stopMockTimers() {
  clearInterval(timer)
  clearInterval(logTimer)
}

function stopPolling() {
  clearInterval(pollTimer)
}

function stopFramePolling() {
  // 已切换为 MJPEG 连续流，保留空函数兼容原调用
}

function refreshResultFrame() {
  // 已切换为 MJPEG 连续流，不再轮询单帧
}

async function pollRealtimeStatus() {
  try {
    const res = await request.get('/realtime/status')
    const s = res.state || {}
    status.value = {
      cpu: Number(s.cpu || 0),
      mem: Number(s.mem || 0),
      temp: Number(s.temp || 0),
      fps: Number(s.fps || 0),
    }
    logs.value = (s.logs || []).map((x) => ({
      id: x.id,
      time: new Date(x.time).toLocaleTimeString(),
      level: x.level || 'info',
      message: x.message || '',
    }))
    // 结果帧由独立高频定时器刷新，这里仅保留兜底地址
    if (!resultVideoSrc.value) {
      resultVideoSrc.value = withTs(s.result_url, '/api/realtime/frame.jpg')
    }
    running.value = Boolean(s.running)
    if (!s.running) {
      stopPolling()
      stopFramePolling()
    }
  } catch (e) {
    stopPolling()
    stopFramePolling()
    if (running.value) {
      ElMessage.warning('实时状态轮询失败，已回退模拟')
      startMockMode('检测已开始（模拟）')
    }
  }
}

async function startRealtime() {
  let res
  if (selectedFile.value) {
    const fd = new FormData()
    fd.append('file', selectedFile.value)
    fd.append('threshold', String(threshold.value))
    fd.append('detect_every', String(detectEvery.value))
    res = await request.post('/realtime/start', fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  } else {
    res = await request.post('/realtime/start', {
      source: source.value,
      threshold: threshold.value,
      detect_every: detectEvery.value,
    })
  }
  backendReady.value = true
  running.value = true
  // 为保证双画面同步，原始流改为后端同源未标注流
  rawVideoSrc.value = withTs('/api/realtime/raw_stream.jpg', '/api/realtime/raw_stream.jpg')
  resultVideoSrc.value = withTs('/api/realtime/frame_stream.jpg', '/api/realtime/frame_stream.jpg')
  stopMockTimers()
  stopPolling()
  stopFramePolling()
  // 状态低频轮询，降低接口压力
  pollTimer = setInterval(pollRealtimeStatus, 1200)
  await pollRealtimeStatus()
  ElMessage.success('检测已开始（后端实时）')
}

async function stopRealtime() {
  await request.post('/realtime/stop')
  running.value = false
  stopPolling()
  stopFramePolling()
  ElMessage.info('检测已停止')
}

async function toggle() {
  if (!running.value) {
    try {
      await startRealtime()
      return
    } catch (e) {
      console.error(e)
      backendReady.value = false
      startMockMode('后端不可用，已使用模拟模式')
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
    stopMockTimers()
    stopFramePolling()
    ElMessage.info('检测已停止')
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
    rawVideoSrc.value = '/demo.mp4'
    resultVideoSrc.value = '/demo.mp4'
  }
}

onUnmounted(() => {
  stopMockTimers()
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
    // 关闭阶段静默处理
  }
}

onMounted(() => {
  window.addEventListener('beforeunload', onBeforeUnload)
})

function toggleRec() {
  recording.value = !recording.value
  ElMessage[recording.value ? 'success' : 'info'](recording.value ? '录制中（前端模拟）' : '已停止录制')
}

function onSelectFile(file) {
  selectedFile.value = file
  source.value = file.name
  ElMessage.success(`已选择视频：${file.name}`)
}

async function pushRealtimeConfig() {
  if (!running.value || !backendReady.value) return
  try {
    await request.post('/realtime/config', {
      threshold: threshold.value,
      detect_every: detectEvery.value,
    })
  } catch (e) {
    console.error(e)
  }
}

watch([threshold, detectEvery], () => {
  clearTimeout(configTimer)
  configTimer = setTimeout(() => {
    pushRealtimeConfig()
  }, 220)
})

</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 1500px;
  margin: 0 auto;
  padding: 16px 20px 40px;
}
.title {
  margin: 0 0 6px;
  color: #082f49;
  font-size: 1.35rem;
  font-weight: 700;
}
.subtitle {
  margin: 0 0 14px;
  color: #475569;
  font-size: 13px;
}
.overview {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 12px;
}
.ov-card {
  border-radius: 12px;
  border: 1px solid rgba(14, 165, 233, 0.25);
  background: linear-gradient(135deg, rgba(240, 249, 255, 0.95), rgba(224, 242, 254, 0.78));
  padding: 12px 14px;
  box-shadow: 0 8px 20px rgba(14, 116, 179, 0.07);
}
.ov-k {
  font-size: 12px;
  color: #64748b;
  margin-bottom: 6px;
}
.ov-v {
  color: #0c4a6e;
  font-size: 16px;
  font-weight: 700;
}
.ov-v.ok {
  color: #15803d;
}
.ov-v.idle {
  color: #64748b;
}
.ov-tip {
  margin-top: 6px;
  font-size: 12px;
  color: #0369a1;
}
.ellipsis {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.streams-wrap {
  position: relative;
}
.row-rel {
  position: relative;
}
.row-rel :deep(.el-col:first-child) {
  position: relative;
}
.dual {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 120px;
}
.side {
  background: rgba(255, 255, 255, 0.94) !important;
}
.mt {
  margin-top: 14px;
}
.hint {
  margin: 12px 0 0;
  font-size: 12px;
  color: #475569;
  line-height: 1.5;
}
code {
  color: #0369a1;
}
@media (max-width: 768px) {
  .overview {
    grid-template-columns: 1fr;
  }
  .dual {
    grid-template-columns: 1fr;
  }
}
</style>
