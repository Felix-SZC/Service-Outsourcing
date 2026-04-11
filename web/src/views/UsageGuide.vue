<template>
  <div class="page">
    <AppHeader />
    <main class="main">
      <el-card class="card" shadow="never">
        <template #header>
          <span class="title">使用方法</span>
        </template>
        <ol class="steps">
          <li>
            <strong>工作模式选择</strong>：登录后可选择「离线智能分析」或「实时监控预警」，根据需求切换。
          </li>
          <li>
            <strong>实时监控预警</strong>：支持本地视频文件、本地绝对路径或 RTSP 流输入。实时展示原始视频流与带有检测框的结果流，下方提供实时 FPS、CPU 等硬件状态。
          </li>
          <li>
            <strong>离线智能分析</strong>：支持上传单个或多个 JPG/PNG/MP4/MOV，逐帧或逐图检测。支持指定显示类别筛选，点击行可放大查看对比效果，并支持导出包含检测框的视频、图片或 JSON 记录。
          </li>
          <li>
            <strong>历史记录</strong>：在顶部导航进入，查看当前账号上传文件的识别记录与分类统计，支持随时回溯查看。
          </li>
        </ol>

        <el-divider />
        <h3 class="sub-title">系统测试指标</h3>
        <ul class="metrics">
          <li><strong>模型精度</strong>：经过数据增强与结构优化，基于 1280 分辨率与切片滑窗推理，测试集 mAP@0.5 达 0.60。</li>
          <li><strong>边缘计算</strong>：适配地瓜机器人（D-Robot）RDK X5 开发板，利用 BPU 实现 INT8 量化硬件加速推理。</li>
          <li><strong>极端场景鲁棒性</strong>：集成多尺度边缘感知融合（MSEAF），针对高空极小目标、高速运动模糊、低能见度气候有针对性增强。</li>
        </ul>
      </el-card>
    </main>
  </div>
</template>

<script setup>
import AppHeader from '@/components/layout/AppHeader.vue'
</script>

<style scoped lang="scss">
.page {
  min-height: 100vh;
  background: transparent;
}
.main {
  max-width: 800px;
  margin: 0 auto;
  padding: 24px 20px 48px;
}
.card {
  background: rgba(255, 255, 255, 0.94) !important;
}
.title {
  font-weight: 700;
  color: #0369a1;
}
.sub-title {
  margin: 6px 0 10px;
  color: #082f49;
  font-size: 1.05rem;
}
.steps {
  margin: 0;
  padding-left: 20px;
  color: #334155;
  line-height: 1.85;
  font-size: 0.95rem;
  li {
    margin-bottom: 14px;
  }
  strong {
    color: #082f49;
  }
  code {
    color: #0369a1;
    font-size: 0.88em;
  }
}
.metrics {
  margin: 0;
  padding-left: 20px;
  color: #334155;
  line-height: 1.75;
  font-size: 0.94rem;
  li {
    margin-bottom: 8px;
  }
}
</style>
