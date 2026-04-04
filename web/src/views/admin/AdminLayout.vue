<template>
  <div class="admin-layout">
    <AdminSidebar />
    <main class="admin-main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import AdminSidebar from '@/components/admin/AdminSidebar.vue'
</script>

<style scoped lang="scss">
.admin-layout {
  display: flex;
  min-height: 100vh;
  background-color: #f0f2f5;
}

.admin-main-content {
  flex-grow: 1;
  padding: 24px;
  overflow-y: auto;
}
</style>
