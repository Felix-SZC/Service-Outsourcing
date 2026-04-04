<template>
  <div class="wrap" ref="wrapRef">
    <video
      v-if="kind === 'video'"
      ref="videoRef"
      class="media"
      :src="url"
      controls
      playsinline
      @loadedmetadata="sync"
      @timeupdate="sync"
    />
    <img v-else-if="kind === 'image'" ref="imgRef" class="media" :src="url" alt="" @load="sync" />
    <canvas ref="cvRef" class="overlay" />
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  url: { type: String, default: '' },
  kind: { type: String, default: '' },
  detections: { type: Array, default: () => [] },
})

const wrapRef = ref(null)
const videoRef = ref(null)
const imgRef = ref(null)
const cvRef = ref(null)

let ro

function getMediaLayout(containerW, containerH) {
  let intrinsicW = 0
  let intrinsicH = 0
  if (props.kind === 'video' && videoRef.value) {
    intrinsicW = videoRef.value.videoWidth || 0
    intrinsicH = videoRef.value.videoHeight || 0
  } else if (props.kind === 'image' && imgRef.value) {
    intrinsicW = imgRef.value.naturalWidth || 0
    intrinsicH = imgRef.value.naturalHeight || 0
  }

  // 无法获取媒体原始尺寸时，退化为铺满容器
  if (!intrinsicW || !intrinsicH) {
    return { drawX: 0, drawY: 0, drawW: containerW, drawH: containerH }
  }

  // 与 object-fit: contain 对齐，计算真实显示区域及留白偏移
  const scale = Math.min(containerW / intrinsicW, containerH / intrinsicH)
  const drawW = intrinsicW * scale
  const drawH = intrinsicH * scale
  const drawX = (containerW - drawW) / 2
  const drawY = (containerH - drawH) / 2
  return { drawX, drawY, drawW, drawH }
}

function draw() {
  const canvas = cvRef.value
  const wrap = wrapRef.value
  if (!canvas || !wrap) return
  const ctx = canvas.getContext('2d')
  const w = wrap.clientWidth
  const h = wrap.clientHeight
  const dpr = window.devicePixelRatio || 1
  canvas.width = w * dpr
  canvas.height = h * dpr
  canvas.style.width = `${w}px`
  canvas.style.height = `${h}px`
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.clearRect(0, 0, w, h)
  const { drawX, drawY, drawW, drawH } = getMediaLayout(w, h)

  props.detections.forEach((d) => {
    const [nx, ny, nw, nh] = d.box
    const x = drawX + nx * drawW
    const y = drawY + ny * drawH
    const bw = nw * drawW
    const bh = nh * drawH
    ctx.strokeStyle = 'rgba(2, 132, 199, 0.95)'
    ctx.lineWidth = 2
    ctx.strokeRect(x, y, bw, bh)
    ctx.fillStyle = 'rgba(14, 165, 233, 0.18)'
    ctx.fillRect(x, y, bw, bh)
    ctx.fillStyle = 'rgba(255, 255, 255, 0.92)'
    ctx.font = '12px sans-serif'
    const text = `${d.label} ${(d.confidence * 100).toFixed(0)}%`
    const tw = ctx.measureText(text).width
    ctx.fillRect(x, Math.max(0, y - 18), tw + 8, 18)
    ctx.fillStyle = '#0369a1'
    ctx.fillText(text, x + 4, Math.max(12, y - 5))
  })
}

function sync() {
  requestAnimationFrame(draw)
}

watch(
  () => props.detections,
  () => sync(),
  { deep: true }
)

watch(
  () => props.url,
  () => sync()
)

onMounted(() => {
  ro = new ResizeObserver(() => sync())
  if (wrapRef.value) ro.observe(wrapRef.value)
  sync()
})

onUnmounted(() => {
  if (ro && wrapRef.value) ro.unobserve(wrapRef.value)
})
</script>

<style scoped>
.wrap {
  position: relative;
  width: 100%;
  aspect-ratio: 16 / 9;
  background: #f1f5f9;
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid rgba(14, 165, 233, 0.35);
}
.wrap.overlay-fill {
  aspect-ratio: unset;
  flex: 1;
  align-self: stretch;
  min-height: min(58vh, 760px);
  display: flex;
  flex-direction: column;
}
.wrap.overlay-fill .media {
  flex: 1;
  min-height: 0;
  object-fit: contain;
}
.wrap.overlay-fill .overlay {
  position: absolute;
  inset: 0;
}
.media {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
  vertical-align: top;
}
.overlay {
  position: absolute;
  left: 0;
  top: 0;
  pointer-events: none;
}
</style>
