/**
 * Mock.js 模拟数据：目标类别、正态近似置信度、时间序列、系统状态
 */
import Mock from 'mockjs'

const CATEGORIES = ['行人', '车辆', '建筑物', '动物', '其他']

/** 生成近似正态分布的置信度 (0.6~0.99) */
function normalConfidence(mean = 0.85, sigma = 0.06) {
  let u = 0
  let v = 0
  while (u === 0) u = Math.random()
  while (v === 0) v = Math.random()
  const z = Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v)
  const x = mean + sigma * z
  return Math.min(0.99, Math.max(0.6, Number(x.toFixed(3))))
}

/** 随机检测框 [x,y,w,h] 归一化 0-1 */
function randomBox() {
  const w = Mock.Random.float(0.08, 0.25, 3, 3)
  const h = Mock.Random.float(0.08, 0.22, 3, 3)
  const x = Mock.Random.float(0.05, 0.95 - w, 3, 3)
  const y = Mock.Random.float(0.05, 0.9 - h, 3, 3)
  return [x, y, w, h]
}

/**
 * 生成一批检测结果
 * @param {number} n 目标数量
 */
export function generateDetections(n = 12) {
  const list = []
  for (let i = 0; i < n; i++) {
    const label = Mock.Random.pick(CATEGORIES)
    list.push({
      id: Mock.Random.guid(),
      label,
      confidence: normalConfidence(),
      box: randomBox(),
    })
  }
  return list
}

/** 按类别统计数量 */
export function countByCategory(detections) {
  const map = {}
  CATEGORIES.forEach((c) => {
    map[c] = 0
  })
  detections.forEach((d) => {
    map[d.label] = (map[d.label] || 0) + 1
  })
  return map
}

/** 时间序列日志（用于实时监控） */
export function generateLogLine() {
  const label = Mock.Random.pick(CATEGORIES)
  const confidence = normalConfidence()
  return {
    t: Date.now(),
    time: Mock.Random.datetime('HH:mm:ss'),
    level: Mock.Random.pick(['info', 'warn', 'alert']),
    message: `检测到「${label}」 置信度 ${confidence.toFixed(2)} 位于区域 ${Mock.Random.integer(1, 9)}`,
    label,
    confidence,
  }
}

/** 动态系统状态 */
export function sampleSystemStatus(prev) {
  const base = prev || { cpu: 42, mem: 58, temp: 48, fps: 24 }
  const jitter = (v, min, max) =>
    Math.min(max, Math.max(min, v + Mock.Random.integer(-3, 3)))
  return {
    cpu: jitter(base.cpu, 15, 95),
    mem: jitter(base.mem, 30, 92),
    temp: jitter(base.temp, 38, 72),
    fps: jitter(base.fps, 18, 30),
  }
}

/** 预置完整演示包（离线分析一键加载） */
export function getPresetOfflineResult() {
  const detections = generateDetections(14)
  return {
    fileName: 'demo_aerial_001.jpg',
    durationMs: 800,
    detections,
    categoryCount: countByCategory(detections),
  }
}

export { CATEGORIES, normalConfidence }
