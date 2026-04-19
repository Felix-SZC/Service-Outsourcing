<template>
  <div class="board" :class="{ compact }">
    <div ref="cpuRef" class="gauge" />
    <div class="nums">
      <div class="cell">
        <div class="k">原视频帧率</div>
        <div class="v">{{ status.sourceFps || '--' }}</div>
      </div>
      <div class="cell">
        <div class="k">推理帧率</div>
        <div class="v">{{ status.inferFps || status.fps || '--' }}</div>
      </div>
      <div class="cell wide">
        <div class="k">内存占用</div>
        <el-progress :percentage="status.mem" :stroke-width="14" striped :color="grad" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  status: {
    type: Object,
    default: () => ({ cpu: 40, mem: 55, temp: 48, fps: 24, sourceFps: 25, inferFps: 24 }),
  },
  compact: { type: Boolean, default: false },
})

const cpuRef = ref(null)
let chart

const grad = '#0284c7'

function render() {
  chart?.setOption({
    backgroundColor: 'transparent',
    series: [
      {
        type: 'gauge',
        startAngle: 200,
        endAngle: -20,
        min: 0,
        max: 100,
        splitNumber: 5,
        radius: '92%',
        axisLine: {
          lineStyle: {
            width: 12,
            color: [
              [0.3, '#22c55e'],
              [0.7, '#eab308'],
              [1, '#ef4444'],
            ],
          },
        },
        pointer: { itemStyle: { color: '#0284c7' } },
        axisTick: { distance: -12 },
        splitLine: { distance: -16, length: 14 },
        axisLabel: { color: '#64748b', distance: 18 },
        detail: {
          valueAnimation: true,
          formatter: '{value}%',
          color: '#082f49',
          fontSize: 18,
        },
        data: [{ value: props.status.cpu, name: 'CPU' }],
      },
    ],
  })
}

watch(
  () => props.status.cpu,
  () => render()
)

watch(
  () => props.compact,
  () => {
    setTimeout(() => chart?.resize(), 50)
  }
)

function onResize() {
  chart?.resize()
}

onMounted(() => {
  chart = echarts.init(cpuRef.value)
  render()
  window.addEventListener('resize', onResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', onResize)
  chart?.dispose()
})
</script>

<style scoped>
.board {
  display: grid;
  grid-template-columns: 200px 1fr;
  gap: 12px;
  align-items: stretch;
}
.board.compact {
  grid-template-columns: 160px 1fr;
}
.board.compact .gauge {
  height: 140px;
}
.board.compact .nums {
  gap: 8px;
}
.board.compact .cell {
  padding: 8px 10px;
}
.board.compact .v {
  font-size: 1.2rem;
}
.gauge {
  height: 180px;
  border-radius: 12px;
  background: linear-gradient(180deg, rgba(224, 242, 254, 0.5), rgba(255, 255, 255, 0.7));
  border: 1px solid rgba(14, 165, 233, 0.2);
}
.nums {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.cell {
  padding: 12px;
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(240, 249, 255, 0.95), rgba(224, 242, 254, 0.7));
  border: 1px solid rgba(14, 165, 233, 0.26);
  box-shadow: 0 8px 20px rgba(14, 116, 179, 0.08);
}
.cell.wide {
  grid-column: 1 / -1;
}
.k {
  font-size: 12px;
  color: #64748b;
  font-weight: 600;
  margin-bottom: 6px;
}
.v {
  font-size: 1.5rem;
  font-weight: 700;
  color: #0369a1;
}
@media (max-width: 900px) {
  .board {
    grid-template-columns: 1fr;
  }
}
</style>
