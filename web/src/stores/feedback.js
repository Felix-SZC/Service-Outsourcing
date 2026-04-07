import { defineStore } from 'pinia'
import { ref } from 'vue'

const FEEDBACK_STORAGE_KEY = 'lingyun_feedback_data'

export const useFeedbackStore = defineStore('feedback', () => {
  const feedbacks = ref([])

  // 初始化从 localStorage 加载数据
  function loadFeedbacks() {
    const stored = localStorage.getItem(FEEDBACK_STORAGE_KEY)
    if (stored) {
      try {
        feedbacks.value = JSON.parse(stored)
      } catch (e) {
        console.error('Failed to parse feedback data', e)
        feedbacks.value = []
      }
    }
  }

  // 持久化到 localStorage
  function persistFeedbacks() {
    localStorage.setItem(FEEDBACK_STORAGE_KEY, JSON.stringify(feedbacks.value))
  }

  // 提交新反馈
  function addFeedback({ content, contactInfo, user }) {
    const now = new Date()
    const localTimeStr = new Date(now.getTime() - (now.getTimezoneOffset() * 60000))
      .toISOString()
      .replace('T', ' ')
      .substring(0, 19)

    const newFeedback = {
      id: Date.now().toString() + Math.random().toString(36).substring(2, 9),
      contactInfo: contactInfo || '',
      content,
      submitTime: localTimeStr,
      status: '待处理', // '待处理' | '已处理' 等
    }
    
    feedbacks.value.unshift(newFeedback) // 新的插在最前面
    persistFeedbacks()
    return newFeedback
  }

  // 更改反馈状态
  function updateFeedbackStatus(id, newStatus) {
    const feedback = feedbacks.value.find(f => f.id === id)
    if (feedback) {
      feedback.status = newStatus
      persistFeedbacks()
      return true
    }
    return false
  }

  // 删除反馈
  function deleteFeedback(id) {
    const index = feedbacks.value.findIndex(f => f.id === id)
    if (index !== -1) {
      feedbacks.value.splice(index, 1)
      persistFeedbacks()
      return true
    }
    return false
  }

  // 批量删除反馈
  function batchDeleteFeedbacks(ids) {
    const initialLength = feedbacks.value.length
    feedbacks.value = feedbacks.value.filter(f => !ids.includes(f.id))
    if (feedbacks.value.length !== initialLength) {
      persistFeedbacks()
      return true
    }
    return false
  }

  // 初始化时加载
  loadFeedbacks()

  return {
    feedbacks,
    addFeedback,
    updateFeedbackStatus,
    deleteFeedback,
    batchDeleteFeedbacks,
  }
})
