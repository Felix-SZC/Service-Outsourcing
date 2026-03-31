import { defineStore } from 'pinia'
import { ref } from 'vue'

const STORAGE_KEY = 'lingyun_upload_history'

/** 初始演示记录（5 条） */
const SEED_RECORDS = [
  {
    id: 'seed-1',
    fileName: 'park_overview_20250318.jpg',
    fileType: 'image',
    createdAt: '2025-03-18 09:15:22',
    status: '已识别',
    targetCount: 9,
    source: '离线分析',
  },
  {
    id: 'seed-2',
    fileName: 'highway_clip_04.mp4',
    fileType: 'video',
    createdAt: '2025-03-19 14:02:51',
    status: '已识别',
    targetCount: 24,
    source: '离线分析',
  },
  {
    id: 'seed-3',
    fileName: 'batch_orchard_01.png',
    fileType: 'image',
    createdAt: '2025-03-20 11:37:06',
    status: '已识别',
    targetCount: 6,
    source: '批量识别',
  },
  {
    id: 'seed-4',
    fileName: 'uav_night_003.jpg',
    fileType: 'image',
    createdAt: '2025-03-21 08:44:19',
    status: '已识别',
    targetCount: 14,
    source: '离线分析',
  },
  {
    id: 'seed-5',
    fileName: 'river_patrol.mov',
    fileType: 'video',
    createdAt: '2025-03-21 16:21:33',
    status: '处理中',
    targetCount: 0,
    source: '批量识别',
  },
]

function readStorage() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return null
    return JSON.parse(raw)
  } catch {
    return null
  }
}

function writeStorage(list) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(list))
}

export const useHistoryStore = defineStore('history', () => {
  const records = ref([])

  function hydrate() {
    const saved = readStorage()
    if (saved && Array.isArray(saved) && saved.length) {
      records.value = saved
    } else {
      records.value = SEED_RECORDS.map((r) => ({ ...r }))
      writeStorage(records.value)
    }
  }

  /**
   * @param {{ fileName: string, fileType: 'image'|'video', targetCount?: number, status?: string, source?: string }} payload
   */
  function addRecord(payload) {
    const row = {
      id: `h-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
      fileName: payload.fileName,
      fileType: payload.fileType,
      createdAt: new Date().toLocaleString('zh-CN', { hour12: false }),
      status: payload.status || '已识别',
      targetCount: payload.targetCount ?? 0,
      source: payload.source || '离线分析',
    }
    records.value.unshift(row)
    writeStorage(records.value)
  }

  hydrate()

  return { records, addRecord, hydrate }
})
