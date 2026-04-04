<template>
  <section class="section intro-section">
    <div class="inner">
      <header class="section-head">
        <el-icon class="head-icon"><Document /></el-icon>
        <h2>系统介绍</h2>
      </header>
      <p class="lead">
        凌云智感——实时航拍智能分析系统面向低空航拍与视频场景，融合深度学习目标检测与可视化能力，支持离线图片/视频分析与在线视频流实时监控，为巡检、安防与应急等场景提供可解释的识别结果与流程化操作体验。
      </p>

      <div class="grid">
        <article class="card">
          <div class="icon-wrap"><el-icon><Monitor /></el-icon></div>
          <h3>项目背景</h3>
          <p>低空无人机与固定摄像设备产生的影像数据规模快速增长，传统人工判读效率低、成本高，亟需自动化、可复现的智能分析链路。</p>
        </article>
        <article class="card">
          <div class="icon-wrap"><el-icon><TrendCharts /></el-icon></div>
          <h3>项目研究</h3>
          <p>围绕目标检测、视频帧处理与结果叠加展示开展研究，形成离线批处理与在线流式处理两套可切换的技术路径。</p>
        </article>
        <article class="card">
          <div class="icon-wrap"><el-icon><Medal /></el-icon></div>
          <h3>项目意义</h3>
          <p>缩短从采集到研判的时间，降低对专业人员的依赖，并为后续告警、归档与统计分析提供结构化数据基础。</p>
        </article>
        <article class="card">
          <div class="icon-wrap"><el-icon><Coin /></el-icon></div>
          <h3>项目前景</h3>
          <p>可扩展更多场景模型与多源数据接入，与业务系统对接后形成「感知—分析—处置」闭环。</p>
        </article>
      </div>
    </div>
  </section>
</template>

<script setup>
import { Document, Monitor, TrendCharts, Medal, Coin } from '@element-plus/icons-vue'
</script>

<style scoped lang="scss">
.section {
  padding: 56px 20px 64px;
  background: linear-gradient(180deg, #ffffff 0%, #f8fafc 50%, #eff6ff 100%);
}
.inner {
  max-width: 1120px;
  margin: 0 auto;
}
.section-head {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 20px;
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
.lead {
  margin: 0 auto 40px;
  max-width: 820px;
  text-align: center;
  font-size: 0.95rem;
  line-height: 1.75;
  color: #64748b;
}
.grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 22px;
}
.card {
  background: #fff;
  border-radius: 14px;
  padding: 22px 18px;
  border: 1px solid #e2e8f0;
  box-shadow: 0 8px 28px rgba(15, 76, 129, 0.06);
  transition: box-shadow 0.2s, border-color 0.2s;
  &:hover {
    border-color: #bae6fd;
    box-shadow: 0 12px 36px rgba(14, 165, 233, 0.12);
  }
}
.icon-wrap {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: linear-gradient(145deg, #e0f2fe, #bae6fd);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 14px;
  font-size: 24px;
  color: #0369a1;
}
h3 {
  margin: 0 0 10px;
  font-size: 1.05rem;
  font-weight: 700;
  color: #0f172a;
}
.card p {
  margin: 0;
  font-size: 0.86rem;
  line-height: 1.65;
  color: #64748b;
}
@media (max-width: 960px) {
  .grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (max-width: 520px) {
  .grid {
    grid-template-columns: 1fr;
  }
}
</style>
