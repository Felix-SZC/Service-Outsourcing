<template>
  <el-card class="section" shadow="never">
    <template #header>
      <div class="section-title">
        <span class="line" />
        处理方式
      </div>
    </template>
    <div v-if="demoMode.showModeHint" class="mode-switch">
      <p class="tip">
        当前模式：{{ demoMode.modeLabel }}。
        <template v-if="demoMode.mode === 'real'">将上传至 Flask，由后端模拟推理流程（可对接真实权重）。</template>
        <template v-else>使用前端预置检测数据与可视化，适合无 GPU 环境路演。</template>
      </p>
    </div>
    <el-row :gutter="20" class="cards">
      <el-col :xs="24" :md="8">
        <div class="card entry" @click="go('/offline')">
          <div class="glow" />
          <h3>离线智能分析</h3>
          <p>上传单张图片或单个视频，对比原图与检测框，统计类别与置信度热力。</p>
          <el-button type="primary" plain>进入</el-button>
        </div>
      </el-col>
      <el-col :xs="24" :md="8">
        <div class="card entry" @click="go('/realtime')">
          <div class="glow alt" />
          <h3>实时监控预警</h3>
          <p>双流显示原始流与结果流，滚动告警日志与系统资源仪表盘。</p>
          <el-button type="primary" plain>进入</el-button>
        </div>
      </el-col>
      <el-col :xs="24" :md="8">
        <div class="card entry batch" @click="go('/batch')">
          <div class="glow batch-glow" />
          <h3>批量上传并识别</h3>
          <p>一次选择多份图片或视频，批量推理并汇总结果，自动写入历史记录。</p>
          <el-button type="primary" plain>进入</el-button>
        </div>
      </el-col>
    </el-row>
  </el-card>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useDemoModeStore } from '@/stores/demoMode'

const router = useRouter()
const demoMode = useDemoModeStore()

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
.mode-switch {
  margin-bottom: 20px;
  padding: 14px 16px;
  border-radius: 12px;
  background: rgba(224, 242, 254, 0.65);
  border: 1px solid rgba(14, 165, 233, 0.35);
}
.tip {
  margin: 0;
  font-size: 0.85rem;
  color: #334155;
  line-height: 1.5;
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
.batch-glow {
  background: radial-gradient(circle, rgba(168, 85, 247, 0.22), transparent 70%);
}
.card.batch {
  border-color: rgba(168, 85, 247, 0.35);
}
</style>
