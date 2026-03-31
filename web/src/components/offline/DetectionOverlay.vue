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

  props.detections.forEach((d) => {
    const [nx, ny, nw, nh] = d.box
    const x = nx * w
    const y = ny * h
    const bw = nw * w
    const bh = nh * h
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
