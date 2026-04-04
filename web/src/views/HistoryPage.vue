<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <h2 class="h2">历史记录</h2>
      <p class="sub">展示您提交的所有分析任务记录。</p>
      <el-card class="card" shadow="never">
        <el-table :data="userTasks" stripe style="width: 100%" empty-text="您还没有任何任务记录">
          <el-table-column prop="id" label="任务ID" width="100" />
          <el-table-column prop="submitTime" label="提交时间" min-width="170" />
          <el-table-column prop="type" label="任务类型" width="100">
            <template #default="{ row }">
              <el-tag size="small" :type="row.type === '离线分析' ? 'primary' : 'success'">{{ row.type }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="fileName" label="文件名" min-width="160" show-overflow-tooltip />
          <el-table-column label="检测详情" min-width="200">
            <template #default="scope">
              <div class="detection-results">
                <el-tag 
                  v-for="(count, category) in scope.row.detection" 
                  :key="category"
                  type="info"
                  size="small"
                  class="detection-tag"
                >
                  {{ category }}: {{ count }}
                </el-tag>
              </div>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="120" align="center">
            <template #default="{ row }">
              <el-button type="primary" link size="small" @click="viewDetails(row)">查看详情</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <!-- 任务详情弹窗 -->
      <el-dialog v-model="dialogVisible" title="检测详情预览" width="75%" append-to-body>
        <div v-if="selectedTask" class="task-details">
          
          <div class="filter-bar">
            <span style="font-weight: 600; margin-right: 12px; color: #334155;">指定显示类别：</span>
            <el-select v-model="filterClasses" multiple placeholder="全部类别 (不选即显示所有)" clearable style="width: 300px;">
              <el-option v-for="cat in categoriesList" :key="cat" :label="cat" :value="cat" />
            </el-select>
          </div>

          <div class="image-comparison">
            <div class="image-container">
              <h4>原始数据</h4>
              <video v-if="selectedTask.fileType === 'video'" :src="selectedTask.originalImage" class="media-preview" controls></video>
              <img v-else :src="selectedTask.originalImage" class="media-preview" />
            </div>
            <div class="image-container">
              <h4>检测结果</h4>
              <!-- Plan B: 无论图片还是视频，全部使用 DetectionOverlay 动态画框，以支持类别过滤 -->
              <div class="overlay-wrap">
                <DetectionOverlay 
                  :key="selectedTask.id"
                  :url="selectedTask.originalImage" 
                  :kind="selectedTask.fileType" 
                  :detections="selectedTask.detections || []" 
                  :frames="selectedTask.frames || []"
                  :displayClasses="filterClasses" 
                  class="overlay-fill"
                />
              </div>
            </div>
          </div>
          
          <div v-if="selectedTask.fileType !== 'video'" class="table-container">
            <h4 style="margin-top: 24px; margin-bottom: 16px; color: #0f172a; font-size: 1.1rem;">类别统计表格</h4>
            <el-table :data="categoryStats" stripe border size="default" style="width: 75%;">
              <el-table-column prop="category" label="类别名称" align="center" />
              <el-table-column prop="count" label="检测数量" align="center" />
            </el-table>
          </div>
        </div>
      </el-dialog>
    </main>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import DetectionOverlay from '@/components/offline/DetectionOverlay.vue'
import { useTaskStore } from '@/stores/tasks'
import { useUserStore } from '@/stores/user'
import { CATEGORIES } from '@/utils/mockData'

const taskStore = useTaskStore()
const userStore = useUserStore()
const categoriesList = ref(['person', 'bicycle', 'car', 'freight_vehicle', 'tricycle', 'bus', 'motor']) // 明确导出到模板

const currentUser = computed(() => userStore.profile?.username)

const userTasks = computed(() => {
  if (!currentUser.value) return []
  return taskStore.tasks.filter(task => task.user === currentUser.value)
})

const dialogVisible = ref(false)
const selectedTask = ref(null)
const filterClasses = ref([]) // 用于记录用户选择的过滤类别

function viewDetails(row) {
  selectedTask.value = row
  filterClasses.value = [] // 每次打开重置过滤条件
  dialogVisible.value = true
}

const categoryStats = computed(() => {
  if (!selectedTask.value || !selectedTask.value.detection) return []
  let stats = Object.entries(selectedTask.value.detection).map(([cat, count]) => ({
    category: cat,
    count
  }))
  if (filterClasses.value.length > 0) {
    stats = stats.filter(s => filterClasses.value.includes(s.category))
  }
  return stats
})
</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 1100px;
  margin: 0 auto;
  padding: 16px 20px 40px;
}
.h2 {
  margin: 0 0 8px;
  color: #082f49;
  font-size: 1.25rem;
  font-weight: 700;
}
.sub {
  margin: 0 0 16px;
  color: #475569;
  font-size: 0.9rem;
}
.card {
  background: rgba(255, 255, 255, 0.94) !important;
}
.detection-results {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.detection-tag {
  margin-right: 5px;
}

/* 弹窗中的详情样式 */
.task-details {
  .filter-bar {
    margin-bottom: 20px;
    background: #f8fafc;
    padding: 12px 16px;
    border-radius: 8px;
    border: 1px solid #e2e8f0;
    display: flex;
    align-items: center;
  }
  .image-comparison {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
  }
  .image-container {
    border: 1px solid #e2e8f0;
    padding: 12px;
    border-radius: 8px;
    background: #f8fafc;
    h4 {
      text-align: center;
      margin-top: 0;
      margin-bottom: 12px;
      color: #0f172a;
    }
  }
  .media-preview {
    width: 100%;
    max-height: 55vh;
    object-fit: contain;
    display: block;
    background: #e2e8f0;
    border-radius: 4px;
  }
  .overlay-wrap {
    position: relative;
    width: 100%;
    min-height: 250px;
    display: flex;
    justify-content: center;
    background: #f1f5f9;
  }
  .overlay-fill {
    width: 100%;
    max-height: 55vh;
  }
  .table-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin-top: 10px;
    padding-bottom: 20px;
  }
}
@media (max-width: 900px) {
  .task-details .image-comparison {
    grid-template-columns: 1fr;
  }
}
</style>
