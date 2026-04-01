<template>
  <div class="floating">
    <div class="head">
      <span>检测日志</span>
      <el-input v-model="keyword" size="small" clearable placeholder="搜索关键词" class="kw" />
      <el-select v-model="levelFilter" size="small" style="width: 100px">
        <el-option label="全部" value="all" />
        <el-option label="告警" value="alert" />
        <el-option label="预警" value="warn" />
        <el-option label="信息" value="info" />
      </el-select>
    </div>
    <el-scrollbar max-height="220px">
      <div
        v-for="item in filtered"
        :key="item.id"
        class="line"
        :class="item.level"
      >
        <span class="time">{{ item.time }}</span>
        {{ item.message }}
      </div>
    </el-scrollbar>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  logs: { type: Array, default: () => [] },
})

const keyword = ref('')
const levelFilter = ref('all')

const filtered = computed(() => {
  return props.logs.filter((x) => {
    if (levelFilter.value !== 'all' && x.level !== levelFilter.value) return false
    if (!keyword.value) return true
    return x.message.includes(keyword.value)
  })
})
</script>

<style scoped lang="scss">
.floating {
  position: absolute;
  z-index: 20;
  left: 16px;
  right: 16px;
  bottom: 16px;
  padding: 12px;
  border-radius: 12px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.96), rgba(248, 252, 255, 0.9));
  border: 1px solid rgba(14, 165, 233, 0.3);
  backdrop-filter: blur(10px);
  box-shadow: 0 10px 26px rgba(14, 116, 179, 0.14);
}
.head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  color: #082f49;
  font-size: 0.85rem;
  font-weight: 600;
}
.kw {
  flex: 1;
  min-width: 120px;
}
.line {
  font-size: 12px;
  color: #334155;
  padding: 6px 0;
  border-bottom: 1px dashed rgba(148, 163, 184, 0.35);
  &.alert {
    color: #dc2626;
  }
  &.warn {
    color: #ca8a04;
  }
}
.time {
  color: #64748b;
  margin-right: 8px;
}
</style>
