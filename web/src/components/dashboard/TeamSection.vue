<template>
  <el-card class="section" shadow="never">
    <template #header>
      <div class="section-title">
        <span class="line" />
        关于团队 · 5D
      </div>
    </template>
    <p class="lead">
      团队聚焦无人机视角下的小目标检测与边缘部署，面向应急救援、交通巡检、智慧农业等低空经济场景，提供可演示的智能分析链路。
    </p>

    <!-- 自定义信息块：标签加粗加大，保证在浅色背景下清晰可读 -->
    <div class="team-info">
      <div class="team-row">
        <div class="team-label">团队名称</div>
        <div class="team-value">5D</div>
      </div>
      <div class="team-row">
        <div class="team-label">成员分工</div>
        <div class="team-value">采用“导师指引+项目负责制”。成员涵盖项目负责、算法开发、嵌入式部署、全栈开发及产品统筹，形成技术与管理的双向赋能闭环。</div>
      </div>
      <div class="team-row">
        <div class="team-label">项目背景</div>
        <div class="team-value">
          低空经济蓬勃发展，但航拍存在目标尺度极小、背景干扰强、运动模糊等痛点。本项目打破“看不清、传不回、算不快”的技术壁垒，构建端云协同的无人机智能感知系统。
        </div>
      </div>
    </div>

    <div class="badges">
      <el-tag v-for="h in honors" :key="h" type="primary" effect="light" class="badge">{{ h }}</el-tag>
    </div>
  </el-card>
</template>

<script setup>
const honors = ['创新创业大赛 · 参赛项目', '低空视觉感知 · 端云协同架构', '小目标检测 · 边缘算力落地']
</script>

<style scoped lang="scss">
.section {
  height: 100%;
  min-height: 320px;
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
  height: 20px;
  background: linear-gradient(180deg, #0ea5e9, #0284c7);
  border-radius: 2px;
}
.lead {
  color: #334155;
  line-height: 1.75;
  margin: 0 0 20px;
  font-size: 0.95rem;
}

.team-info {
  display: flex;
  flex-direction: column;
  gap: 14px;
  margin-bottom: 16px;
  padding: 16px 18px;
  border-radius: 12px;
  background: linear-gradient(135deg, rgba(224, 242, 254, 0.85), rgba(255, 255, 255, 0.95));
  border: 1px solid rgba(14, 165, 233, 0.35);
}

.team-row {
  display: grid;
  grid-template-columns: 120px 1fr;
  gap: 14px 20px;
  align-items: start;
}

@media (max-width: 600px) {
  .team-row {
    grid-template-columns: 1fr;
    gap: 6px;
  }
}

.team-label {
  font-size: 1rem;
  font-weight: 800;
  color: #075985;
  letter-spacing: 0.06em;
  line-height: 1.5;
  padding-top: 2px;
}

.team-value {
  font-size: 0.95rem;
  font-weight: 500;
  color: #0f172a;
  line-height: 1.7;
}

.badges {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.badge {
  border-color: rgba(14, 165, 233, 0.45) !important;
}
</style>
