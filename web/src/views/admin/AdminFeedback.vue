<template>
  <div class="admin-page">
    <el-card shadow="never" class="header-card">
      <h2>反馈管理</h2>
      <p>查看、管理并删除用户提交的反馈意见。您可以按状态或时间排序。</p>
    </el-card>

    <div class="toolbar" style="margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center;">
      <div class="left">
        <el-button 
          type="danger" 
          :disabled="selectedRows.length === 0"
          @click="handleBatchDelete"
          plain
        >
          删除选中的反馈 ({{ selectedRows.length }})
        </el-button>
      </div>
      <div class="right" style="display: flex; gap: 16px; align-items: center;">
        <el-radio-group v-model="sortOrder" size="default">
          <el-radio-button label="desc">最新优先</el-radio-button>
          <el-radio-button label="asc">最早优先</el-radio-button>
        </el-radio-group>
        <el-select v-model="filterStatus" placeholder="按状态筛选" clearable style="width: 150px;">
          <el-option label="全部状态" value="" />
          <el-option label="待处理" value="待处理" />
          <el-option label="处理中" value="处理中" />
          <el-option label="已解决" value="已解决" />
          <el-option label="技术暂缓" value="技术暂缓" />
          <el-option label="无效反馈" value="无效反馈" />
          <el-option label="重复反馈" value="重复反馈" />
        </el-select>
      </div>
    </div>

    <el-card shadow="never">
      <el-table 
        ref="feedbackTableRef"
        :data="paginatedFeedbacks" 
        stripe 
        style="width: 100%"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="id" label="反馈ID" width="160" show-overflow-tooltip />
        <!-- 移除了提交者列 -->
        <el-table-column prop="contactInfo" label="联系方式" width="160" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.contactInfo">{{ row.contactInfo }}</span>
            <span v-else style="color: #94a3b8;">未留联系方式</span>
          </template>
        </el-table-column>
        <el-table-column prop="submitTime" label="提交时间" width="180" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" disable-transitions>
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button size="small" type="primary" link @click="openViewDialog(row)">
              处理 / 详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div class="pagination-container">
        <el-pagination
          background
          layout="prev, pager, next, jumper, ->, total"
          :total="filteredFeedbacks.length"
          :page-size="pageSize"
          v-model:current-page="currentPage"
        />
      </div>
    </el-card>

    <!-- 详情弹窗 -->
    <el-dialog v-model="dialogVisible" title="反馈详情" width="600px">
      <div v-if="selectedFeedback" class="feedback-details">
        <div class="info-block">
          <div class="info-item"><strong>提交时间：</strong> {{ selectedFeedback.submitTime }}</div>
          <div class="info-item"><strong>联系方式：</strong> {{ selectedFeedback.contactInfo || '未填写' }}</div>
        </div>
        
        <div class="content-block">
          <strong>反馈内容：</strong>
          <div class="text-box user-text">{{ selectedFeedback.content }}</div>
        </div>

        <div class="status-block mt-4">
          <strong>当前状态：</strong>
          <el-select v-model="currentEditStatus" style="width: 140px; margin-left: 10px;">
            <el-option label="待处理" value="待处理" />
            <el-option label="处理中" value="处理中" />
            <el-option label="已解决" value="已解决" />
            <el-option label="技术暂缓" value="技术暂缓" />
            <el-option label="无效反馈" value="无效反馈" />
            <el-option label="重复反馈" value="重复反馈" />
          </el-select>
        </div>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button type="danger" @click="deleteSelected" plain style="float: left;">删除此反馈</el-button>
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button 
            type="primary" 
            @click="saveStatus" 
            :loading="submitting"
          >
            保存更改
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useFeedbackStore } from '@/stores/feedback'
import { ElMessage, ElMessageBox } from 'element-plus'

const feedbackStore = useFeedbackStore()

const allFeedbacks = computed(() => feedbackStore.feedbacks)
const currentPage = ref(1)
const pageSize = ref(10)

// 排序和过滤状态
const sortOrder = ref('desc') // 'desc' 最新, 'asc' 最早
const filterStatus = ref('')
const selectedRows = ref([])

// 过滤和排序后的数据
const filteredFeedbacks = computed(() => {
  let result = [...allFeedbacks.value]
  
  if (filterStatus.value) {
    result = result.filter(f => f.status === filterStatus.value)
  }
  
  result.sort((a, b) => {
    const timeA = new Date(a.submitTime).getTime()
    const timeB = new Date(b.submitTime).getTime()
    return sortOrder.value === 'desc' ? timeB - timeA : timeA - timeB
  })
  
  return result
})

const paginatedFeedbacks = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredFeedbacks.value.slice(start, end)
})

const dialogVisible = ref(false)
const selectedFeedback = ref(null)
const currentEditStatus = ref('')
const submitting = ref(false)
const feedbackTableRef = ref(null)

function handleSelectionChange(selection) {
  selectedRows.value = selection
}

async function handleBatchDelete() {
  if (selectedRows.value.length === 0) return
  
  try {
    await ElMessageBox.confirm(
      `确定要删除选中的 ${selectedRows.value.length} 条反馈吗？此操作不可恢复。`,
      '警告',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    const ids = selectedRows.value.map(r => r.id)
    const success = feedbackStore.batchDeleteFeedbacks(ids)
    
    if (success) {
      ElMessage.success(`已删除 ${ids.length} 条反馈`)
      // 如果当前页被删空，回到上一页
      if (paginatedFeedbacks.value.length === 0 && currentPage.value > 1) {
        currentPage.value--
      }
      // 手动清空表格的选中状态，防止 selectedRows 状态与 UI 脱节
      if (feedbackTableRef.value) {
        feedbackTableRef.value.clearSelection()
      }
    } else {
      ElMessage.error('删除失败')
    }
  } catch (error) {
    // 用户点击取消
  }
}

async function deleteSelected() {
  if (!selectedFeedback.value) return
  
  try {
    await ElMessageBox.confirm(
      '确定要删除此条反馈吗？此操作不可恢复。',
      '警告',
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    const success = feedbackStore.deleteFeedback(selectedFeedback.value.id)
    if (success) {
      ElMessage.success('反馈已删除')
      dialogVisible.value = false
      // 如果当前页被删空，回到上一页
      if (paginatedFeedbacks.value.length === 0 && currentPage.value > 1) {
        currentPage.value--
      }
      // 如果被删除的行在选中列表中，也要清空表格的选中状态以防 UI 不一致
      if (feedbackTableRef.value) {
        feedbackTableRef.value.clearSelection()
      }
    } else {
      ElMessage.error('删除失败')
    }
  } catch (error) {
    // 用户点击取消
  }
}

function getStatusType(status) {
  const map = {
    '待处理': 'warning',
    '处理中': 'primary',
    '已解决': 'success',
    '技术暂缓': 'danger',
    '无效反馈': 'info',
    '重复反馈': 'info'
  }
  return map[status] || 'info'
}

function openViewDialog(row) {
  selectedFeedback.value = row
  currentEditStatus.value = row.status
  dialogVisible.value = true
}

async function saveStatus() {
  // 若未修改状态，直接关闭即可
  if (currentEditStatus.value === selectedFeedback.value.status) {
    dialogVisible.value = false
    return
  }

  submitting.value = true
  // 模拟网络请求延迟
  await new Promise(r => setTimeout(r, 400))
  
  const success = feedbackStore.updateFeedbackStatus(selectedFeedback.value.id, currentEditStatus.value)
  if (success) {
    ElMessage.success('反馈状态已更新')
    dialogVisible.value = false
  } else {
    ElMessage.error('操作失败，找不到该记录')
  }
  submitting.value = false
}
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
.feedback-details {
  .info-block {
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    margin-bottom: 16px;
    padding: 12px;
    background: #f8fafc;
    border-radius: 8px;
    .info-item {
      font-size: 14px;
      color: #334155;
    }
  }
  .content-block {
    strong {
      color: #0f172a;
      font-size: 14px;
    }
  }
  .text-box {
    margin-top: 8px;
    padding: 12px;
    border-radius: 6px;
    font-size: 14px;
    line-height: 1.6;
    white-space: pre-wrap;
    &.user-text {
      background: #f1f5f9;
      color: #334155;
      border-left: 4px solid #cbd5e1;
    }
  }
  .mt-4 {
    margin-top: 20px;
    strong {
      color: #0f172a;
      font-size: 14px;
    }
  }
}
</style>
