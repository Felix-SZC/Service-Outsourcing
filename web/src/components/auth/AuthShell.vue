<template>
  <div class="auth-shell">
    <div class="bg-blur" />
    <ParticleBackground />
    <div class="grid-lines" />
    <div class="content">
      <slot />
    </div>
  </div>
</template>

<script setup>
import ParticleBackground from './ParticleBackground.vue'
</script>

<style scoped lang="scss">
.auth-shell {
  min-height: 100vh;
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(145deg, #93c5fd 0%, #bfdbfe 35%, #e0f2fe 70%, #f0f9ff 100%);
}
.bg-blur {
  position: absolute;
  inset: -20%;
  background: radial-gradient(circle at 25% 25%, rgba(255, 255, 255, 0.65), transparent 50%),
    radial-gradient(circle at 75% 70%, rgba(14, 165, 233, 0.2), transparent 55%);
  filter: blur(2px);
  z-index: 0;
}
.grid-lines {
  position: absolute;
  inset: 0;
  background-image: linear-gradient(rgba(14, 165, 233, 0.12) 1px, transparent 1px),
    linear-gradient(90deg, rgba(14, 165, 233, 0.12) 1px, transparent 1px);
  background-size: 48px 48px;
  pointer-events: none;
  z-index: 1;
}
.content {
  position: relative;
  z-index: 2;
  width: 100%;
  max-width: 440px;
  padding: 24px;
}
</style>
