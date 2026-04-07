<template>
  <section class="section feedback-section">
    <div class="inner">
      <header class="section-head">
        <el-icon class="head-icon"><ChatDotRound /></el-icon>
        <h2>用户反馈</h2>
      </header>
      <p class="intro">
        我们非常重视用户的反馈意见。如果您有任何关于系统使用体验的建议或意见，欢迎与我们联系。我们将不断改进，以提供更好的服务。
      </p>
      
      <el-input
        v-model="contactInfo"
        placeholder="您的联系方式（邮箱/手机号，选填）"
        class="contact-input"
        clearable
      >
        <template #prefix>
          <el-icon><Message /></el-icon>
        </template>
      </el-input>

      <el-input
        v-model="text"
        type="textarea"
        :rows="6"
        placeholder="请在此处输入更多文字..."
        class="textarea mt-3"
      />
      <div class="actions">
        <el-button type="primary" size="large" round :loading="loading" @click="submit">
          <el-icon class="btn-icon"><Upload /></el-icon>
          提交反馈
        </el-button>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { ChatDotRound, Upload, Message } from '@element-plus/icons-vue'
import { useFeedbackStore } from '@/stores/feedback'
import { useUserStore } from '@/stores/user'

const feedbackStore = useFeedbackStore()
const userStore = useUserStore()

const text = ref('')
const contactInfo = ref('')
const loading = ref(false)

async function submit() {
  if (!text.value.trim()) {
    ElMessage.warning('请先填写反馈内容')
    return
  }
  loading.value = true
  await new Promise((r) => setTimeout(r, 500))
  
  // 提交到 store
  feedbackStore.addFeedback({
    content: text.value.trim(),
    contactInfo: contactInfo.value.trim(),
    // 不再传递 user 信息，强制匿名
  })

  ElMessage.success('感谢您的反馈，我们已收到。')
  text.value = ''
  contactInfo.value = ''
  loading.value = false
}
</script>

<style scoped lang="scss">
.section {
  padding: 40px 20px 72px;
  background: linear-gradient(180deg, #f8fafc 0%, #e8f4fc 100%);
}
.inner {
  max-width: 720px;
  margin: 0 auto;
}
.section-head {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 16px;
  padding-top: 8px;
  border-top: 2px solid #0369a1;
}
.head-icon {
  font-size: 26px;
  color: #0284c7;
}
h2 {
  margin: 0;
  font-size: 1.45rem;
  font-weight: 800;
  color: #0369a1;
}
.intro {
  margin: 0 0 18px;
  font-size: 0.88rem;
  line-height: 1.75;
  color: #94a3b8;
  text-align: center;
}
.contact-input {
  margin-bottom: 12px;
  :deep(.el-input__wrapper) {
    border-radius: 8px;
    padding-left: 12px;
    box-shadow: 0 0 0 1px #cbd5e1 inset;
    &:focus-within {
      box-shadow: 0 0 0 1px #0284c7 inset;
    }
  }
}
.mt-3 {
  margin-top: 12px;
}
.textarea {
  :deep(.el-textarea__inner) {
    border-radius: 10px;
    border-color: #cbd5e1;
    font-size: 0.92rem;
    &:focus {
      border-color: #0284c7;
    }
  }
}
.actions {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
.btn-icon {
  margin-right: 6px;
  vertical-align: middle;
}
</style>
