<template>
  <div class="admin-page">
    <el-card shadow="never" class="header-card">
      <h2>数据处理监控</h2>
      <p>查看所有用户提交的分析任务及其结果。</p>
    </el-card>

    <el-card shadow="never">
       <el-table :data="paginatedTasks" stripe style="width: 100%">
        <el-table-column prop="id" label="任务ID" width="100" />
        <el-table-column prop="user" label="提交用户" width="120" />
        <el-table-column prop="submitTime" label="处理时间" width="180" />
        <el-table-column prop="type" label="任务类型" width="120">
           <template #default="scope">
            <el-tag :type="scope.row.type === '离线分析' ? 'primary' : 'success'" disable-transitions>
              {{ scope.row.type }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="检测结果">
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
        <el-table-column label="操作" width="120">
          <template #default="scope">
            <el-button size="small" type="primary" link @click="handleViewDetails(scope.row)">
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination-container">
        <el-pagination
          background
          layout="prev, pager, next, jumper, ->, total"
          :total="allTasks.length"
          :page-size="pageSize"
          v-model:current-page="currentPage"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" title="任务详情" width="75%">
      <div v-if="selectedTask" class="task-details">
        <h3>任务ID: {{ selectedTask.id }}</h3>
        <p><strong>用户:</strong> {{ selectedTask.user }} | <strong>时间:</strong> {{ selectedTask.submitTime }}</p>

        <div class="filter-bar">
          <span style="font-weight: 600; margin-right: 12px; color: #334155;">指定显示类别：</span>
          <el-select v-model="filterClasses" multiple placeholder="全部类别 (不选即显示所有)" clearable style="width: 300px;">
            <el-option v-for="cat in categoriesList" :key="cat" :label="cat" :value="cat" />
          </el-select>
        </div>

        <div class="image-comparison">
          <div class="image-container">
            <h4>原始数据</h4>
            <div class="media-wrap">
              <video v-if="selectedTask.fileType === 'video'" :src="selectedTask.originalImage" class="media-preview" controls></video>
              <img v-else :src="selectedTask.originalImage" class="media-preview" alt="Original Data" />
            </div>
          </div>
          <div class="image-container">
            <h4>处理结果</h4>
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
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">关闭</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useTaskStore } from '@/stores/tasks'
import DetectionOverlay from '@/components/offline/DetectionOverlay.vue'
import { CATEGORIES } from '@/utils/mockData'

const taskStore = useTaskStore()
const allTasks = computed(() => taskStore.tasks) // No need to sort here as we add new tasks to the beginning
const categoriesList = ref(['person', 'bicycle', 'car', 'freight_vehicle', 'tricycle', 'bus', 'motor']) // 明确导出到模板

const currentPage = ref(1);
const pageSize = ref(10);
const dialogVisible = ref(false);
const selectedTask = ref(null);
const filterClasses = ref([]);

const paginatedTasks = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value;
  const end = start + pageSize.value;
  return allTasks.value.slice(start, end);
});

const handleViewDetails = (task) => {
  selectedTask.value = task;
  filterClasses.value = [];
  dialogVisible.value = true;
};
</script>

<style scoped lang="scss">
.header-card {
  margin-bottom: 24px;
  border: none;
}
.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 24px;
}
.detection-results {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.detection-tag {
  margin-right: 5px;
}
.task-details {
  .filter-bar {
    margin-top: 15px;
    margin-bottom: -5px;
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
    margin-top: 20px;
    
    .image-container {
      border: 1px solid #e2e8f0;
      padding: 12px;
      border-radius: 8px;
      background: #f8fafc;
      display: flex;
      flex-direction: column;
      h4 {
        margin-top: 0;
        margin-bottom: 12px;
        text-align: center;
        color: #0f172a;
      }
    }
  }
  .media-wrap,
  .overlay-wrap {
    width: 100%;
    height: min(55vh, 560px);
    border-radius: 6px;
    overflow: hidden;
    background: #f1f5f9;
  }
  .media-preview {
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
    background: #e2e8f0;
  }
  .overlay-wrap {
    position: relative;
    display: flex;
    justify-content: center;
  }
  .overlay-fill {
    width: 100%;
    height: 100%;
  }
}
</style>
