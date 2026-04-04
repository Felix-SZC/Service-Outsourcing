<template>
  <section class="section flow-section">
    <div class="inner">
      <header class="section-head">
        <el-icon class="head-icon"><Document /></el-icon>
        <h2>使用流程</h2>
      </header>

      <div class="timeline-wrap">
        <div class="timeline-line" aria-hidden="true" />

        <div class="steps">
          <div class="step step-up">
            <div class="box">
              <strong class="step-label">Step1：登录系统</strong>
              <p class="step-detail">1. 管理员登录</p>
              <p class="step-detail">2. 普通用户登录</p>
              <span class="badge">历史记录</span>
            </div>
            <div class="arrow up" aria-hidden="true" />
          </div>

          <div class="step step-down">
            <div class="arrow down" aria-hidden="true" />
            <div class="box">
              <strong class="step-label">Step2：选择处理模式</strong>
              <p class="step-detail">在「离线智能分析」与「实时监控预警」之间选择其一。</p>
            </div>
          </div>

          <div class="step step-up">
            <div class="box">
              <strong class="step-label">Step3：上传或接入</strong>
              <p class="step-detail">离线模式：上传图片或视频文件；在线模式：接入视频流并配置参数。</p>
            </div>
            <div class="arrow up" aria-hidden="true" />
          </div>

          <div class="step step-down">
            <div class="arrow down" aria-hidden="true" />
            <div class="box">
              <strong class="step-label">Step4：识别与查看结果</strong>
              <p class="step-detail">启动检测后查看叠加可视化、图表与日志，可按需保存或导出。</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { Document } from '@element-plus/icons-vue'
</script>

<style scoped lang="scss">
.section {
  padding: 48px 20px 64px;
  background: linear-gradient(180deg, #eff6ff 0%, #f8fafc 45%, #ffffff 100%);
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
  margin-bottom: 36px;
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

.timeline-wrap {
  position: relative;
  padding: 24px 0 8px;
}
.timeline-line {
  position: absolute;
  left: 8%;
  right: 8%;
  top: 50%;
  height: 4px;
  margin-top: -2px;
  background: linear-gradient(90deg, #bae6fd, #0284c7, #bae6fd);
  border-radius: 4px;
  opacity: 0.85;
}

.steps {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  position: relative;
  z-index: 1;
  align-items: flex-start;
}

.step {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}
.step-up {
  padding-bottom: 48px;
}
.step-down {
  padding-top: 48px;
}

.arrow {
  width: 0;
  height: 0;
  border-left: 10px solid transparent;
  border-right: 10px solid transparent;
  flex-shrink: 0;
}
.arrow.up {
  border-bottom: 14px solid #0284c7;
  margin-top: 10px;
}
.arrow.down {
  border-top: 14px solid #0284c7;
  margin-bottom: 10px;
}

.box {
  background: #fff;
  border: 1px solid #cbd5e1;
  border-radius: 12px;
  padding: 14px 12px;
  min-height: 120px;
  box-shadow: 0 6px 20px rgba(15, 76, 129, 0.08);
  width: 100%;
  max-width: 220px;
}
.step-label {
  display: block;
  font-size: 0.82rem;
  color: #0369a1;
  margin-bottom: 8px;
}
.step-detail {
  margin: 4px 0;
  font-size: 0.78rem;
  line-height: 1.5;
  color: #64748b;
}
.badge {
  display: inline-block;
  margin-top: 8px;
  font-size: 0.7rem;
  padding: 2px 8px;
  border-radius: 999px;
  background: #e0f2fe;
  color: #0369a1;
}

@media (max-width: 900px) {
  .timeline-line {
    display: none;
  }
  .steps {
    grid-template-columns: 1fr;
    max-width: 400px;
    margin: 0 auto;
  }
  .step-up,
  .step-down {
    padding: 0;
  }
  .box {
    max-width: none;
  }
}
</style>
