<template>
  <div class="bar">
    <el-button :type="running ? 'danger' : 'primary'" @click="$emit('toggle')">
      {{ running ? '停止检测' : '开始检测' }}
    </el-button>
    <div class="field src">
      <span>视频源</span>
      <el-input
        v-model="source"
        size="small"
        placeholder="demo.mp4 / 本地绝对路径 / rtsp://..."
        style="width: 280px"
        @input="onSource"
      />
    </div>
    <el-button @click="pickVideo">选择视频</el-button>
    <input
      ref="fileInputRef"
      type="file"
      accept=".mp4,.mov,.avi,.mkv"
      style="display: none"
      @change="onFileChange"
    />
    <div class="field">
      <span>置信度阈值</span>
      <el-slider
        v-model="threshold"
        :min="0.5"
        :max="0.99"
        :step="0.01"
        style="width: 200px"
        @input="onTh"
      />
      <span class="num">{{ threshold.toFixed(2) }}</span>
    </div>
    <div class="field">
      <span>抽帧间隔</span>
      <el-input-number
        v-model="detectEvery"
        :min="1"
        :max="10"
        :step="1"
        size="small"
        @change="onDetectEvery"
      />
    </div>
    <el-button :type="recording ? 'warning' : 'default'" @click="$emit('record')">
      {{ recording ? '停止录制' : '开始录制' }}
    </el-button>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  threshold: { type: Number, default: 0.7 },
  source: { type: String, default: 'demo.mp4' },
  detectEvery: { type: Number, default: 5 },
  running: { type: Boolean, default: false },
  recording: { type: Boolean, default: false },
})

const emit = defineEmits(['toggle', 'record', 'update:threshold', 'update:source', 'update:detectEvery'])

const threshold = ref(props.threshold)
const source = ref(props.source)
const detectEvery = ref(props.detectEvery)
const fileInputRef = ref(null)

watch(
  () => props.threshold,
  (v) => {
    threshold.value = v
  }
)
watch(
  () => props.source,
  (v) => {
    source.value = v
  }
)
watch(
  () => props.detectEvery,
  (v) => {
    detectEvery.value = v
  }
)

function onTh(v) {
  emit('update:threshold', v)
}
function onSource(v) {
  emit('update:source', v)
}
function onDetectEvery(v) {
  emit('update:detectEvery', Number(v || 1))
}
function pickVideo() {
  fileInputRef.value?.click()
}
function onFileChange(e) {
  const f = e.target?.files?.[0]
  if (!f) return
  emit('select-file', f)
}
</script>

<style scoped>
.bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px;
  padding: 14px 16px;
  border-radius: 14px;
  background: linear-gradient(135deg, rgba(248, 252, 255, 0.95), rgba(224, 242, 254, 0.75));
  border: 1px solid rgba(14, 165, 233, 0.3);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.85), 0 10px 22px rgba(14, 116, 179, 0.08);
}
.field {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #1e293b;
  font-size: 0.9rem;
  font-weight: 600;
}
.field.src {
  min-width: 320px;
}
.num {
  width: 44px;
  color: #075985;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}
</style>
