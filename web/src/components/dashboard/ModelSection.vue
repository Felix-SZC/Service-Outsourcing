<template>
  <el-card class="section" shadow="never">
    <template #header>
      <div class="section-title">
        <span class="line" />
        模型技术 · YOLOv26-MSEAF-P2
      </div>
    </template>
    <div class="arch-wrap">
      <img src="/model.png" class="arch-img" alt="YOLOv26-MSEAF-P2 模型结构图" />
    </div>
    <ul class="points">
      <li>MSEAF 模块：多尺度边缘感知融合，保留微弱轮廓信息</li>
      <li>四尺度检测头：引入 P2 层，大幅提升微小目标检出率</li>
      <li>切片滑窗推理：打破固定尺寸物理瓶颈，突破极小像素目标召回极限</li>
    </ul>
    <el-row :gutter="12" class="metrics">
      <el-col :span="8">
        <div class="metric">
          <div class="v">mAP@0.5</div>
          <div class="n">0.60*</div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="metric">
          <div class="v">核心优化器</div>
          <div class="n">MuSGD</div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="metric">
          <div class="v">模型规模</div>
          <div class="n">Small</div>
        </div>
      </el-col>
    </el-row>
    <p class="hint">* 基于 1280 高分辨率及切片滑窗机制测试所得。</p>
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
