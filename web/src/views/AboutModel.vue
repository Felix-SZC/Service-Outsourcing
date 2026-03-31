<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <ModelSection />
    </main>
  </div>
</template>

<script setup>
import AppHeader from '@/components/layout/AppHeader.vue'
import ModelSection from '@/components/dashboard/ModelSection.vue'
</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 900px;
  margin: 0 auto;
  padding: 24px 20px 48px;
}
</style>
