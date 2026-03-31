<template>
  <canvas ref="canvasRef" class="particle-canvas" />
</template>

<script setup>
import { onMounted, onUnmounted, ref } from 'vue'

const canvasRef = ref(null)
let raf = 0
const particles = []

function initParticles(w, h) {
  particles.length = 0
  const n = Math.floor((w * h) / 18000)
  for (let i = 0; i < n; i++) {
    particles.push({
      x: Math.random() * w,
      y: Math.random() * h,
      r: Math.random() * 2 + 0.5,
      vx: (Math.random() - 0.5) * 0.35,
      vy: (Math.random() - 0.5) * 0.35,
      a: Math.random() * 0.5 + 0.2,
    })
  }
}

function tick() {
  const canvas = canvasRef.value
  if (!canvas) return
  const ctx = canvas.getContext('2d')
  const w = canvas.width
  const h = canvas.height
  ctx.fillStyle = 'rgba(255, 255, 255, 0.12)'
  ctx.fillRect(0, 0, w, h)
  particles.forEach((p) => {
    p.x += p.vx
    p.y += p.vy
    if (p.x < 0 || p.x > w) p.vx *= -1
    if (p.y < 0 || p.y > h) p.vy *= -1
    const grd = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 4)
    grd.addColorStop(0, `rgba(14, 165, 233, ${p.a * 0.9})`)
    grd.addColorStop(1, 'rgba(56, 189, 248, 0)')
    ctx.fillStyle = grd
    ctx.beginPath()
    ctx.arc(p.x, p.y, p.r * 3, 0, Math.PI * 2)
    ctx.fill()
  })
  raf = requestAnimationFrame(tick)
}

function resize() {
  const canvas = canvasRef.value
  if (!canvas) return
  const parent = canvas.parentElement
  canvas.width = parent.clientWidth
  canvas.height = parent.clientHeight
  initParticles(canvas.width, canvas.height)
}

onMounted(() => {
  resize()
  window.addEventListener('resize', resize)
  tick()
})

onUnmounted(() => {
  window.removeEventListener('resize', resize)
  cancelAnimationFrame(raf)
})
</script>

<style scoped>
.particle-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}
</style>
