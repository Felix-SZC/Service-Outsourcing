<template>
  <div class="wrap" :class="{ 'overlay-fill': isFill }" ref="wrapRef">
    <video
      v-if="kind === 'video'"
      ref="videoRef"
      class="media"
      :src="url"
      controls
      playsinline
      @loadedmetadata="sync"
      @play="startAnimation"
      @pause="stopAnimation"
      @seeked="sync"
      @timeupdate="sync"
    />
    <img v-else-if="kind === 'image'" ref="imgRef" class="media" :src="url" alt="" @load="sync" />
    <canvas ref="cvRef" class="overlay" />
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted, computed } from 'vue'

const props = defineProps({
  url: { type: String, default: '' },
  kind: { type: String, default: '' },
  detections: { type: Array, default: () => [] },
  displayClasses: { type: Array, default: () => [] },
  frames: { type: Array, default: () => [] },
})

const wrapRef = ref(null)
const videoRef = ref(null)
const imgRef = ref(null)
const cvRef = ref(null)

const isFill = computed(() => wrapRef.value?.classList.contains('overlay-fill'))

let ro
let rafId = null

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

  if (!intrinsicW || !intrinsicH) return null

  const scale = Math.min(containerW / intrinsicW, containerH / intrinsicH)
  const drawW = intrinsicW * scale
  const drawH = intrinsicH * scale
  return {
    drawX: (containerW - drawW) / 2,
    drawY: (containerH - drawH) / 2,
    drawW,
    drawH
  }
}

function draw() {
  const canvas = cvRef.value
  const wrap = wrapRef.value
  if (!canvas || !wrap) return
  const ctx = canvas.getContext('2d')
  const w = wrap.clientWidth
  const h = wrap.clientHeight
  if (w === 0 || h === 0) {
    if (props.kind === 'video') setTimeout(sync, 100)
    return
  }

  const dpr = window.devicePixelRatio || 1
  if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
    canvas.width = w * dpr
    canvas.height = h * dpr
    canvas.style.width = `${w}px`
    canvas.style.height = `${h}px`
  }
  
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
  ctx.clearRect(0, 0, w, h)
  
  const layout = getMediaLayout(w, h)
  if (!layout) {
    // 如果还没加载好尺寸，过会儿再试
    if (props.kind === 'video' && !videoRef.value?.videoWidth) {
      setTimeout(sync, 100)
    }
    return
  }
  const { drawX, drawY, drawW, drawH } = layout

  let currentDets = props.detections
  if (props.kind === 'video' && videoRef.value) {
    if (props.frames && props.frames.length > 0) {
      const curTimeMs = videoRef.value.currentTime * 1000
      let bestFrame = props.frames[0]
      let minDiff = Math.abs(bestFrame.ts_ms - curTimeMs)
      for (let i = 1; i < props.frames.length; i++) {
        const diff = Math.abs(props.frames[i].ts_ms - curTimeMs)
        if (diff < minDiff) {
          minDiff = diff
          bestFrame = props.frames[i]
        } else if (props.frames[i].ts_ms > curTimeMs + 500) {
          break
        }
      }
      if (bestFrame) currentDets = bestFrame.detections || []
      else currentDets = [] // 没找到对应帧则不画
    } else {
      // 视频模式下，如果没提供 frames，则不显示 summary detections 的框（那些只是为了统计）
      currentDets = []
    }
  }

  const filteredDets = props.displayClasses && props.displayClasses.length > 0
    ? currentDets.filter(d => props.displayClasses.includes(d.label))
    : currentDets;

  filteredDets.forEach((d) => {
    const [nx, ny, nw, nh] = d.box
    const x = drawX + nx * drawW
    const y = drawY + ny * drawH
    const bw = nw * drawW
    const bh = nh * drawH
    
    ctx.strokeStyle = '#fbbf24'
    ctx.lineWidth = 1.5
    ctx.strokeRect(x, y, bw, bh)
    ctx.fillStyle = 'rgba(251, 191, 36, 0.1)'
    ctx.fillRect(x, y, bw, bh)
    
    const text = `${d.label} ${(d.confidence * 100).toFixed(0)}%`
    ctx.font = '500 11px sans-serif' // 减小字号
    
    // 去掉矩形背景，直接画文字
    ctx.fillStyle = '#fbbf24' // 文字使用和边框一样的黄色，保证清晰度
    ctx.fillText(text, x, Math.max(12, y - 5))
  })
}

function sync() {
  requestAnimationFrame(draw)
}

function startAnimation() {
  if (rafId) cancelAnimationFrame(rafId)
  const anim = () => {
    draw()
    if (videoRef.value && !videoRef.value.paused) {
      rafId = requestAnimationFrame(anim)
    }
  }
  rafId = requestAnimationFrame(anim)
}

function stopAnimation() {
  if (rafId) cancelAnimationFrame(rafId)
}

watch(() => props.detections, sync, { deep: true })
watch(() => props.displayClasses, sync, { deep: true })
watch(() => props.url, (v) => {
  if (props.kind === 'video' && videoRef.value) {
    videoRef.value.load()
    videoRef.value.play().catch(() => {})
  }
  sync()
})

onMounted(() => {
  ro = new ResizeObserver(sync)
  if (wrapRef.value) ro.observe(wrapRef.value)
  sync()
})

onUnmounted(() => {
  if (ro && wrapRef.value) ro.unobserve(wrapRef.value)
  if (rafId) cancelAnimationFrame(rafId)
})
</script>

<style scoped>
.wrap {
  position: relative;
  width: 100%;
  aspect-ratio: 16 / 9;
  background: transparent;
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid rgba(14, 165, 233, 0.35);
}
.wrap.overlay-fill {
  aspect-ratio: unset;
  flex: 1;
  align-self: stretch;
  display: flex;
  flex-direction: column;
}
.wrap.overlay-fill .media {
  flex: 1;
  min-height: 0;
  object-fit: contain;
}
.media {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}
.overlay {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
</style>
