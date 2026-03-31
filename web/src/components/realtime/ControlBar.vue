<template>
  <div class="bar">
    <el-button :type="running ? 'danger' : 'primary'" @click="$emit('toggle')">
      {{ running ? '停止检测' : '开始检测' }}
    </el-button>
    <div class="field">
      <span>报警阈值</span>
      <el-slider
        v-model="threshold"
        :min="0.5"
        :max="0.99"
        :step="0.01"
        style="width: 200px"
        @input="onTh"
      />
      <span class="num">{{ threshold.toFixed(2) }}</span>
    </div>
    <el-button :type="recording ? 'warning' : 'default'" @click="$emit('record')">
      {{ recording ? '停止录制' : '开始录制' }}
    </el-button>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  threshold: { type: Number, default: 0.75 },
  running: { type: Boolean, default: false },
  recording: { type: Boolean, default: false },
})

const emit = defineEmits(['toggle', 'record', 'update:threshold'])

const threshold = ref(props.threshold)

watch(
  () => props.threshold,
  (v) => {
    threshold.value = v
  }
)

function onTh(v) {
  emit('update:threshold', v)
}
</script>

<style scoped>
.bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px;
  padding: 12px 16px;
  border-radius: 12px;
  background: rgba(224, 242, 254, 0.75);
  border: 1px solid rgba(14, 165, 233, 0.35);
}
.field {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #334155;
  font-size: 0.9rem;
  font-weight: 500;
}
.num {
  width: 44px;
  color: #0369a1;
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}
</style>
