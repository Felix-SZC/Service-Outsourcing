<template>
  <section class="section faq-section">
    <div class="inner">
      <header class="section-head">
        <el-icon class="head-icon"><List /></el-icon>
        <h2>常见问题</h2>
      </header>

      <el-collapse v-model="active" class="faq-collapse">
        <el-collapse-item title="上传的图片或视频需要满足什么要求？" name="1">
          <p>
            请尽量使用清晰、无严重压缩伪影的素材；避免极端过曝或过暗。视频建议帧率与分辨率在系统提示的推荐范围内，以保证预处理与检测稳定。
          </p>
        </el-collapse-item>
        <el-collapse-item title="系统的检测结果是否可靠？" name="2">
          <p>
            模型在验证集上具备较高检测指标，但识别结果仅供辅助参考。涉及安全与执法等场景时，仍需结合现场复核与人工研判。
          </p>
        </el-collapse-item>
        <el-collapse-item title="系统可以检测哪些类型的目标？" name="3">
          <p>
            具体类别以当前部署的模型版本为准，一般覆盖常见航拍场景下的典型目标。可在「关于模型」或离线/实时页面查看系统说明。
          </p>
        </el-collapse-item>
        <el-collapse-item title="是否会储存用户的检测数据？" name="4">
          <p>
            在您同意《用户隐私保护协议》的前提下，系统可能保存与检测、操作相关的必要数据，用于服务优化、质量统计与问题排查。具体保存范围、期限与安全措施以协议约定及系统管理要求为准。
          </p>
        </el-collapse-item>
      </el-collapse>
    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue'
import { List } from '@element-plus/icons-vue'

const active = ref(['1'])
</script>

<style scoped lang="scss">
.section {
  padding: 48px 20px 40px;
  background: linear-gradient(180deg, #e0f2fe 0%, #f1f5f9 50%, #f8fafc 100%);
}
.inner {
  max-width: 800px;
  margin: 0 auto;
}
.section-head {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 2px solid #0369a1;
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

.faq-collapse {
  border: none;
  background: transparent;
  :deep(.el-collapse-item) {
    margin-bottom: 10px;
    border-radius: 12px;
    overflow: hidden;
    border: 1px solid #cbd5e1;
    background: #fff;
    box-shadow: 0 4px 16px rgba(15, 76, 129, 0.06);
  }
  :deep(.el-collapse-item__header) {
    font-weight: 700;
    color: #0f172a;
    padding: 14px 16px;
    border: none;
    background: #fff;
  }
  :deep(.el-collapse-item__wrap) {
    border: none;
    background: #f8fafc;
  }
  :deep(.el-collapse-item__content) {
    padding: 0 16px 16px;
    font-size: 0.9rem;
    line-height: 1.7;
    color: #475569;
  }
}
</style>
