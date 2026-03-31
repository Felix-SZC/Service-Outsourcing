<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <h2 class="title">实时监控预警</h2>
      <div class="streams-wrap">
        <el-row :gutter="16" class="row-rel">
          <el-col :xs="24" :md="14">
            <div class="dual">
              <StreamPanel
                label="原始流"
                variant="raw"
                :running="running"
                :video-src="videoSrc"
              />
              <StreamPanel
                label="检测输出"
                variant="result"
                :running="running"
                :video-src="videoSrc"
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
                :running="running"
                :recording="recording"
                @toggle="toggle"
                @record="toggleRec"
              />
              <p class="hint">提示：将 <code>public/demo.mp4</code> 放入项目可播放真实循环视频；否则使用画布模拟流。</p>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import AppHeader from '@/components/layout/AppHeader.vue'
import StreamPanel from '@/components/realtime/StreamPanel.vue'
import AlertLogPanel from '@/components/realtime/AlertLogPanel.vue'
import StatusBoard from '@/components/realtime/StatusBoard.vue'
import ControlBar from '@/components/realtime/ControlBar.vue'
import { generateLogLine, sampleSystemStatus } from '@/utils/mockData'

const running = ref(false)
const recording = ref(false)
const threshold = ref(0.75)
const status = ref({ cpu: 38, mem: 52, temp: 46, fps: 24 })
const logs = ref([])
const videoSrc = ref('/demo.mp4')

let timer
let logTimer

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

function toggle() {
  running.value = !running.value
  if (running.value) {
    ElMessage.success('检测已开始（模拟）')
    timer = setInterval(tick, 900)
    logTimer = setInterval(pushLog, 1400)
  } else {
    ElMessage.info('检测已停止')
    clearInterval(timer)
    clearInterval(logTimer)
  }
}

function toggleRec() {
  recording.value = !recording.value
  ElMessage[recording.value ? 'success' : 'info'](recording.value ? '录制中（前端模拟）' : '已停止录制')
}

onUnmounted(() => {
  clearInterval(timer)
  clearInterval(logTimer)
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
  margin: 0 0 16px;
  color: #082f49;
  font-size: 1.25rem;
  font-weight: 700;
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
  .dual {
    grid-template-columns: 1fr;
  }
}
</style>
