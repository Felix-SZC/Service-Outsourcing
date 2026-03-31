<template>
  <div class="charts">
    <div ref="pieRef" class="chart" />
    <div ref="barRef" class="chart" />
    <div ref="heatRef" class="chart tall" />
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'
import { CATEGORIES } from '@/utils/mockData'

const props = defineProps({
  categoryCount: { type: Object, default: () => ({}) },
  detections: { type: Array, default: () => [] },
})

const pieRef = ref(null)
const barRef = ref(null)
const heatRef = ref(null)
let pieChart
let barChart
let heatChart

const colors = ['#0284c7', '#2563eb', '#16a34a', '#ca8a04', '#9333ea']

function buildPie() {
  const data = CATEGORIES.map((name) => ({
    name,
    value: props.categoryCount[name] || 0,
  })).filter((d) => d.value > 0)
  pieChart?.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'item' },
    series: [
      {
        type: 'pie',
        radius: ['40%', '68%'],
        itemStyle: { borderRadius: 6 },
        label: { color: '#334155' },
        data: data.length
          ? data
          : [{ name: '暂无', value: 1, itemStyle: { color: '#cbd5e1' } }],
      },
    ],
    color: colors,
  })
}

function buildBar() {
  const cats = CATEGORIES
  const vals = cats.map((c) => props.categoryCount[c] || 0)
  barChart?.setOption({
    backgroundColor: 'transparent',
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 12, top: 28, bottom: 28 },
    xAxis: {
      type: 'category',
      data: cats,
      axisLabel: { color: '#475569', fontSize: 10 },
    },
    yAxis: { type: 'value', axisLabel: { color: '#475569' }, splitLine: { lineStyle: { color: 'rgba(148,163,184,0.35)' } } },
    series: [
      {
        type: 'bar',
        data: vals,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#38bdf8' },
            { offset: 1, color: '#0284c7' },
          ]),
        },
        barWidth: '45%',
      },
    ],
  })
}

/** 置信度热力：类别 × 分桶 */
function buildHeat() {
  const bucketRanges = [
    [0.6, 0.7],
    [0.7, 0.8],
    [0.8, 0.9],
    [0.9, 1.001],
  ]
  const bucketLabels = ['0.6-0.7', '0.7-0.8', '0.8-0.9', '0.9-1.0']
  const data = []
  CATEGORIES.forEach((c, ci) => {
    bucketRanges.forEach((range, bi) => {
      const n = props.detections.filter(
        (d) => d.label === c && d.confidence >= range[0] && d.confidence < range[1]
      ).length
      data.push([bi, ci, n])
    })
  })
  const maxVal = Math.max(1, ...data.map((d) => d[2]))

  heatChart?.setOption({
    backgroundColor: 'transparent',
    tooltip: { position: 'top' },
    grid: { left: 72, right: 16, top: 24, bottom: 32 },
    xAxis: {
      type: 'category',
      data: bucketLabels,
      splitArea: { show: true },
      axisLabel: { color: '#475569', fontSize: 10 },
    },
    yAxis: {
      type: 'category',
      data: CATEGORIES,
      splitArea: { show: true },
      axisLabel: { color: '#475569', fontSize: 10 },
    },
    visualMap: {
      min: 0,
      max: maxVal,
      calculable: false,
      orient: 'horizontal',
      left: 'center',
      bottom: 2,
      inRange: { color: ['#e0f2fe', '#0284c7'] },
      textStyle: { color: '#475569', fontSize: 10 },
    },
    series: [
      {
        type: 'heatmap',
        data,
        label: { show: true, color: '#334155', fontSize: 10 },
        emphasis: { itemStyle: { shadowBlur: 10, shadowColor: 'rgba(0,0,0,0.5)' } },
      },
    ],
  })
}

function rebuild() {
  buildPie()
  buildBar()
  buildHeat()
}

watch(
  () => [props.categoryCount, props.detections],
  () => rebuild(),
  { deep: true }
)

onMounted(() => {
  pieChart = echarts.init(pieRef.value)
  barChart = echarts.init(barRef.value)
  heatChart = echarts.init(heatRef.value)
  rebuild()
  window.addEventListener('resize', resize)
})

function resize() {
  pieChart?.resize()
  barChart?.resize()
  heatChart?.resize()
}

onUnmounted(() => {
  window.removeEventListener('resize', resize)
  pieChart?.dispose()
  barChart?.dispose()
  heatChart?.dispose()
})
</script>

<style scoped>
.charts {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-height: 520px;
}
.chart {
  flex: 1;
  min-height: 160px;
}
.chart.tall {
  min-height: 220px;
}
</style>
