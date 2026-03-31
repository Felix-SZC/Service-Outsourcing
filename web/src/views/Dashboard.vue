<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <section class="intro">
        <h1>处理方式</h1>
        <p>选择离线分析、实时监控或批量上传；可在下方切换演示模式。</p>
      </section>
      <ModeCards />
    </main>
  </div>
</template>

<script setup>
import AppHeader from '@/components/layout/AppHeader.vue'
import ModeCards from '@/components/dashboard/ModeCards.vue'
</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 1320px;
  margin: 0 auto;
  padding: 20px 24px 48px;
}
.intro {
  margin-bottom: 20px;
  h1 {
    margin: 0 0 8px;
    font-size: 1.5rem;
    color: #082f49;
    font-weight: 700;
  }
  p {
    margin: 0;
    color: #475569;
    font-size: 0.95rem;
  }
}
</style>
