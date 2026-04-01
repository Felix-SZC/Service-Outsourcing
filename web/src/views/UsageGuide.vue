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
            <strong>演示模式</strong>：由项目代码预先配置为「真实模型处理」（需启动 Flask 后端）或「预输出演示模式」（纯前端模拟）。
          </li>
          <li>
            <strong>离线智能分析</strong>：支持上传单个或多个 JPG/PNG/MP4/MOV，逐个识别并写入历史记录；可切换查看单文件叠加结果并导出 JSON。
          </li>
          <li>
            <strong>实时监控预警</strong>：查看双流模拟画面、告警日志与 CPU/内存等仪表盘；可放入 <code>public/demo.mp4</code> 播放真实循环视频。
          </li>
          <li>
            <strong>历史记录</strong>：在顶部导航进入，查看已上传文件的识别记录；新产生的上传会追加到列表顶部。
          </li>
          <li>
            <strong>管理员</strong>：使用「管理员登录」后，顶部会出现「登录统计」，可查看系统内用户登录情况（演示数据）。
          </li>
        </ol>

        <el-divider />
        <h3 class="sub-title">系统测试指标（示例）</h3>
        <ul class="metrics">
          <li><strong>精度</strong>：可展示 mAP50 / mAP50-95、Recall、Precision（替换为你的实测值）。</li>
          <li><strong>速度</strong>：记录单文件推理耗时与批量平均耗时（毫秒级），后端接口返回 `inference_ms`。</li>
          <li><strong>鲁棒性</strong>：建议展示遮挡/小目标/低光等场景样例，并附误检漏检说明。</li>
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
