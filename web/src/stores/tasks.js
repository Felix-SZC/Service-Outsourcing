import { defineStore } from 'pinia'
import { ref } from 'vue'
import { useUserStore } from './user'

const ALL_TASKS_KEY = 'lingyun_all_tasks'

export const useTaskStore = defineStore('tasks', () => {
  // --- State ---
  const parsedData = JSON.parse(localStorage.getItem(ALL_TASKS_KEY) || '[]');
  const tasks = ref(Array.isArray(parsedData) ? parsedData : [])

  // --- Actions ---
  function persistTasks() {
    try {
      localStorage.setItem(ALL_TASKS_KEY, JSON.stringify(tasks.value))
    } catch (e) {
      if (e.name === 'QuotaExceededError' || e.name === 'NS_ERROR_DOM_QUOTA_REACHED') {
        console.warn('LocalStorage quota exceeded. Truncating tasks...')
        // 如果满了，删掉最后 5 条旧记录再试一次
        if (tasks.value.length > 5) {
          tasks.value.splice(-5)
          persistTasks()
        }
      }
    }
  }

  function addTask(taskData) {
    const userStore = useUserStore()
    const currentUser = userStore.profile?.username || '未知用户'

    // 获取本地时区的格式化时间，例如: "2024-04-05 14:30:00"
    const now = new Date();
    const localTimeStr = new Date(now.getTime() - (now.getTimezoneOffset() * 60000))
      .toISOString()
      .replace('T', ' ')
      .substring(0, 19);

    const newTask = {
      id: tasks.value.length > 0 ? tasks.value[0].id + 1 : 7001,
      user: currentUser,
      submitTime: localTimeStr,
      type: taskData.type || '离线分析',
      fileType: taskData.fileType || 'image', // 标记是视频还是图片
      fileName: taskData.fileName || 'unknown',
      detection: taskData.categoryCount || {}, // 真正的检测统计数据
      detections: taskData.detections || [], // 具体的框坐标
      originalImage: taskData.originalImage || '',
      processedImage: taskData.processedImage || '',
      ...taskData,
    };

    tasks.value.unshift(newTask); // 将新任务添加到列表开头
    persistTasks();
  }

  return {
    tasks,
    addTask,
  }
})
