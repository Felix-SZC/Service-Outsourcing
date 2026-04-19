<template>
  <el-card class="section" shadow="never">
    <template #header>
      <div class="section-title">
        <span class="line" />
        处理方式
      </div>
    </template>
    <el-row :gutter="20" class="cards">
      <el-col :xs="24" :md="12">
        <div class="card entry" @click="go('/offline')">
          <div class="glow" />
          <h3>离线智能分析</h3>
          <p>上传单个或多个图片/视频，支持逐个识别、结果叠加查看与统计导出。</p>
          <el-button type="primary" plain>进入</el-button>
        </div>
      </el-col>
      <el-col :xs="24" :md="12">
        <div class="card entry" @click="go('/realtime')">
          <div class="glow alt" />
          <h3>实时监控预警</h3>
          <p>双流显示原始流与结果流，滚动告警日志与系统资源仪表盘。</p>
          <el-button type="primary" plain>进入</el-button>
        </div>
      </el-col>
    </el-row>
  </el-card>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

function go(path) {
  router.push(path)
}
</script>

<style scoped lang="scss">
.section {
  margin-top: 4px;
}
.section-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 700;
  font-size: 1.05rem;
  color: #0369a1;
}
.line {
  width: 4px;
  height: 18px;
  background: linear-gradient(180deg, #0ea5e9, #0284c7);
  border-radius: 2px;
}
.cards {
  margin-top: 4px;
}
.card.entry {
  position: relative;
  overflow: hidden;
  border-radius: 14px;
  padding: 22px 20px 18px;
  min-height: 200px;
  cursor: pointer;
  background: linear-gradient(145deg, rgba(255, 255, 255, 0.95), rgba(224, 242, 254, 0.75));
  border: 1px solid rgba(14, 165, 233, 0.35);
  transition: transform 0.22s ease, box-shadow 0.22s ease;
  margin-bottom: 8px;
  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 32px rgba(14, 116, 179, 0.15);
  }
  h3 {
    margin: 0 0 10px;
    color: #082f49;
    font-size: 1.15rem;
    font-weight: 700;
  }
  p {
    margin: 0 0 16px;
    color: #475569;
    font-size: 0.9rem;
    line-height: 1.55;
  }
}
.glow {
  position: absolute;
  right: -40px;
  top: -40px;
  width: 120px;
  height: 120px;
  background: radial-gradient(circle, rgba(14, 165, 233, 0.35), transparent 70%);
  pointer-events: none;
}
.glow.alt {
  background: radial-gradient(circle, rgba(59, 130, 246, 0.28), transparent 70%);
}
</style>
