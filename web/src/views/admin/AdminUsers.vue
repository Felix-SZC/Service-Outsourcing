<template>
  <div class="admin-page">
    <el-card shadow="never" class="header-card">
      <h2>用户管理</h2>
      <p>在这里您可以查看系统中的所有注册用户，并对他们进行管理。</p>
    </el-card>

    <el-card shadow="never">
      <el-table :data="paginatedUsers" stripe style="width: 100%">
        <el-table-column prop="id" label="用户ID" width="100" />
        <el-table-column prop="username" label="用户名" width="180" />
        <el-table-column prop="registrationDate" label="注册时间" />
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button size="small" type="primary" @click="handleResetPassword(scope.row)">
              重置密码
            </el-button>
            <el-button size="small" type="danger" disabled>
              禁用账户
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination
          background
          layout="prev, pager, next, jumper, ->, total"
          :total="allUsers.length"
          :page-size="pageSize"
          v-model:current-page="currentPage"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const allUsers = computed(() => 
  [...userStore.users].sort((a, b) => b.registrationDate.localeCompare(a.registrationDate))
)

const currentPage = ref(1);
const pageSize = ref(10);

const paginatedUsers = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value;
  const end = start + pageSize.value;
  return allUsers.value.slice(start, end);
});

const handleResetPassword = (user) => {
  ElMessageBox.confirm(`确定要为用户 "${user.username}" 重置密码吗？新密码将以安全的方式通知用户（此为模拟操作）。`, '重置密码确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning',
  })
    .then(() => {
      ElMessage({
        type: 'success',
        message: `用户 "${user.username}" 的密码已重置成功。`,
      });
    })
    .catch(() => {
      ElMessage({
        type: 'info',
        message: '操作已取消',
      });
    });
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
</style>