<template>
  <el-card class="section" shadow="never">
    <template #header>
      <div class="section-title">
        <span class="line" />
        模型技术 · YOLOv26
      </div>
    </template>
    <div class="arch-wrap">
      <svg viewBox="0 0 360 140" class="arch-svg" xmlns="http://www.w3.org/2000/svg">
        <defs>
          <linearGradient id="g1" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" style="stop-color: #38bdf8; stop-opacity: 1" />
            <stop offset="100%" style="stop-color: #0284c7; stop-opacity: 1" />
          </linearGradient>
        </defs>
        <rect x="10" y="40" width="70" height="60" rx="6" fill="rgba(186,230,253,0.9)" stroke="#0284c7" stroke-width="1.5" />
        <text x="45" y="75" text-anchor="middle" fill="#0f172a" font-size="11" font-weight="600">Backbone</text>
        <path d="M85 70 H110" stroke="#0284c7" stroke-width="2" />
        <rect x="115" y="30" width="80" height="80" rx="6" fill="rgba(224,242,254,0.95)" stroke="#0ea5e9" stroke-width="1.5" />
        <text x="155" y="75" text-anchor="middle" fill="#0f172a" font-size="11" font-weight="600">Neck · FPN</text>
        <path d="M200 70 H225" stroke="#0284c7" stroke-width="2" />
        <rect x="230" y="35" width="110" height="70" rx="6" fill="rgba(255,255,255,0.95)" stroke="url(#g1)" stroke-width="2" />
        <text x="285" y="68" text-anchor="middle" fill="#082f49" font-size="11" font-weight="600">Head · 多尺度检测</text>
        <text x="285" y="88" text-anchor="middle" fill="#475569" font-size="9">小目标特征增强</text>
      </svg>
    </div>
    <ul class="points">
      <li>多尺度特征融合，提升极小目标召回</li>
      <li>轻量化设计，便于机载边缘推理</li>
      <li>与业务告警联动，支持阈值与录制策略</li>
    </ul>
    <el-row :gutter="12" class="metrics">
      <el-col :span="8">
        <div class="metric">
          <div class="v">mAP@0.5</div>
          <div class="n">0.72*</div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="metric">
          <div class="v">推理延迟</div>
          <div class="n">&lt; 25ms*</div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="metric">
          <div class="v">参数量</div>
          <div class="n">轻量档</div>
        </div>
      </el-col>
    </el-row>
    <p class="hint">* 演示用指标，非官方评测结果；训练数据含合成与公开航拍子集。</p>
  </el-card>
</template>

<script setup>
</script>

<style scoped lang="scss">
.section {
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
  height: 18px;
  background: linear-gradient(180deg, #0ea5e9, #0284c7);
  border-radius: 2px;
}
.arch-wrap {
  background: rgba(224, 242, 254, 0.55);
  border-radius: 10px;
  padding: 8px;
  margin-bottom: 10px;
  border: 1px solid rgba(14, 165, 233, 0.3);
}
.arch-svg {
  width: 100%;
  height: auto;
  display: block;
}
.points {
  margin: 0 0 12px;
  padding-left: 18px;
  color: #334155;
  font-size: 0.9rem;
  line-height: 1.6;
}
.metrics {
  margin-bottom: 8px;
}
.metric {
  text-align: center;
  padding: 10px 6px;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid rgba(14, 165, 233, 0.35);
}
.metric .v {
  font-size: 0.75rem;
  color: #64748b;
  font-weight: 600;
}
.metric .n {
  font-size: 1rem;
  font-weight: 700;
  color: #0284c7;
  margin-top: 4px;
}
.hint {
  font-size: 0.75rem;
  color: #64748b;
  margin: 0;
}
</style>
