<template>
  <div class="stream-box" :class="{ large }">
    <div class="tag">{{ label }}</div>
    <div v-if="showWaiting" class="waiting">
      <div class="waiting-title">已选择视频源</div>
      <div class="waiting-sub">点击「开始检测」后显示实时画面</div>
    </div>
    <img
      v-else-if="showImage"
      class="vid"
      :src="videoSrc"
      @click="openPreview"
      @error="useFallback = true"
    />
    <video
      v-else-if="videoSrc && !useFallback"
      ref="videoRef"
      class="vid"
      :src="videoSrc"
      autoplay
      muted
      loop
      playsinline
      @click="openPreview"
      @error="useFallback = true"
    />
    <canvas v-else ref="cvRef" class="cv" />
    <button
      v-if="videoSrc && !useFallback"
      class="zoom-btn"
      type="button"
      @click="openPreview"
    >
      放大
    </button>
    <div v-if="rtspUrl" class="rtsp">RTSP: {{ rtspUrl }}</div>
    <el-dialog
      v-model="previewVisible"
      width="80%"
      top="6vh"
      :title="`${label}`"
      append-to-body
    >
      <img
        v-if="showImage"
        class="preview-media"
        :src="videoSrc"
      />
      <video
        v-else
        class="preview-media"
        :src="videoSrc"
        controls
        autoplay
        muted
        loop
        playsinline
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted, watch } from 'vue'

const props = defineProps({
  label: { type: String, default: '' },
  /** 本地或后端回传的视频/图片地址，public/demo.mp4 可自动播放 */
  videoSrc: { type: String, default: '/demo.mp4' },
  variant: { type: String, default: 'raw' },
  rtspUrl: { type: String, default: 'rtsp://192.168.1.100:554/uav' },
  running: { type: Boolean, default: false },
  /** 大屏模式：占满更高视口，适合主界面双路预览 */
  large: { type: Boolean, default: false },
})

const videoRef = ref(null)
const cvRef = ref(null)
const useFallback = ref(false)
const previewVisible = ref(false)
const showImage = computed(() => {
  const src = String(props.videoSrc || '')
  if (!src) return false
  if (/^data:image\//i.test(src)) return true
  return /\.(jpg|jpeg|png|webp)(\?|$)/i.test(src)
})
const showWaiting = computed(() => !props.running && !props.videoSrc)
let raf = 0
let t = 0

function stopFallbackLoop() {
  if (raf) {
    cancelAnimationFrame(raf)
    raf = 0
  }
}

function maybeStartFallbackLoop() {
  if (showWaiting.value) {
    stopFallbackLoop()
    return
  }
  if (!(useFallback.value || !props.videoSrc)) {
    stopFallbackLoop()
    return
  }
  if (raf) return
  drawFallback()
}

function openPreview() {
  if (!props.videoSrc || useFallback.value) return
  previewVisible.value = true
}

function drawFallback() {
  if (!(useFallback.value || !props.videoSrc)) {
    stopFallbackLoop()
    return
  }
  const cv = cvRef.value
  if (!cv) return
  const ctx = cv.getContext('2d')
  const w = cv.width
  const h = cv.height
  ctx.fillStyle = '#e0f2fe'
  ctx.fillRect(0, 0, w, h)
  const grd = ctx.createLinearGradient(0, 0, w, h)
  grd.addColorStop(0, 'rgba(186, 230, 253, 1)')
  grd.addColorStop(1, 'rgba(224, 242, 254, 1)')
  ctx.fillStyle = grd
  ctx.fillRect(0, 0, w, h)
  ctx.strokeStyle = 'rgba(14, 165, 233, 0.2)'
  for (let x = 0; x < w; x += 32) {
    ctx.beginPath()
    ctx.moveTo(x, 0)
    ctx.lineTo(x, h)
    ctx.stroke()
  }
  for (let y = 0; y < h; y += 32) {
    ctx.beginPath()
    ctx.moveTo(0, y)
    ctx.lineTo(w, y)
    ctx.stroke()
  }
  const scanY = (t * 1.2) % h
  const sg = ctx.createLinearGradient(0, scanY - 40, 0, scanY + 40)
  sg.addColorStop(0, 'rgba(14,165,233,0)')
  sg.addColorStop(0.5, 'rgba(14,165,233,0.15)')
  sg.addColorStop(1, 'rgba(14,165,233,0)')
  ctx.fillStyle = sg
  ctx.fillRect(0, scanY - 40, w, 80)

  if (props.variant === 'result' && props.running) {
    ctx.strokeStyle = 'rgba(34, 197, 94, 0.9)'
    ctx.lineWidth = 2
    for (let i = 0; i < 4; i++) {
      const bx = ((t * 0.01 + i * 0.17) % 1) * w * 0.7 + w * 0.05
      const by = ((i * 0.23 + t * 0.008) % 1) * h * 0.65 + h * 0.1
      ctx.strokeRect(bx, by, 56, 40)
      ctx.fillStyle = 'rgba(34, 197, 94, 0.25)'
      ctx.fillRect(bx, by, 56, 40)
    }
  }
  ctx.fillStyle = '#475569'
  ctx.font = '600 13px sans-serif'
  ctx.fillText(props.variant === 'raw' ? '原始视频流' : '检测叠加输出', 14, 24)
  t += 1
  raf = requestAnimationFrame(drawFallback)
}

function resize() {
  const cv = cvRef.value
  if (!cv) return
  const parent = cv.parentElement
  cv.width = parent.clientWidth
  cv.height = parent.clientHeight
}

onMounted(() => {
  useFallback.value = false
  setTimeout(() => {
    if (!props.videoSrc) useFallback.value = true
    maybeStartFallbackLoop()
  }, 0)
  resize()
  window.addEventListener('resize', resize)
  maybeStartFallbackLoop()
})

watch(
  () => props.videoSrc,
  () => {
    useFallback.value = false
    maybeStartFallbackLoop()
  }
)

watch(
  () => useFallback.value,
  () => {
    maybeStartFallbackLoop()
  }
)

watch(
  () => showWaiting.value,
  () => {
    maybeStartFallbackLoop()
  }
)

onUnmounted(() => {
  window.removeEventListener('resize', resize)
  stopFallbackLoop()
})
</script>

<style scoped>
.stream-box {
  position: relative;
  width: 100%;
  aspect-ratio: 16 / 9;
  background: #e0f2fe;
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid rgba(14, 165, 233, 0.35);
}
.stream-box.large {
  aspect-ratio: auto;
  min-height: clamp(260px, 54vh, 820px);
  height: clamp(260px, 54vh, 820px);
}
.tag {
  position: absolute;
  z-index: 3;
  left: 10px;
  top: 10px;
  padding: 4px 10px;
  font-size: 12px;
  font-weight: 600;
  color: #0369a1;
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid rgba(14, 165, 233, 0.4);
  border-radius: 6px;
}
.waiting {
  position: absolute;
  inset: 0;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background: linear-gradient(180deg, rgba(240, 249, 255, 0.96), rgba(224, 242, 254, 0.88));
  color: #0369a1;
  text-align: center;
}
.waiting-title {
  font-size: 16px;
  font-weight: 700;
}
.waiting-sub {
  font-size: 13px;
  color: #64748b;
}
.vid,
.cv {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  cursor: zoom-in;
}
.zoom-btn {
  position: absolute;
  z-index: 4;
  right: 8px;
  top: 8px;
  border: 1px solid rgba(14, 165, 233, 0.4);
  background: rgba(255, 255, 255, 0.92);
  color: #0369a1;
  font-size: 12px;
  border-radius: 6px;
  padding: 2px 8px;
  cursor: pointer;
}
.rtsp {
  position: absolute;
  z-index: 3;
  right: 8px;
  bottom: 8px;
  font-size: 11px;
  color: #64748b;
  max-width: 70%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.preview-media {
  display: block;
  width: 100%;
  max-height: 75vh;
  object-fit: contain;
  background: #000;
}
</style>
