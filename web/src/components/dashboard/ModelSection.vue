<template>
  <el-card class="section" shadow="never">
    <template #header>
      <div class="section-title">
        <span class="line" />
        模型技术 · YOLOv26
      </div>
    </template>
    <div class="arch-wrap">
      <img src="/model.png" class="arch-img" alt="YOLOv26 模型结构图" />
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
.arch-img {
  width: 100%;
  height: auto;
  display: block;
  border-radius: 8px;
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
