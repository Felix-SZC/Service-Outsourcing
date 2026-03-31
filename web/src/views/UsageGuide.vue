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
            <strong>离线智能分析</strong>：上传单张 JPG/PNG 或单个 MP4/MOV，查看原图与检测框对比及统计图表；结果可导出 JSON。
          </li>
          <li>
            <strong>批量上传并识别</strong>：一次选择多份媒体文件，批量执行识别，汇总每张的检测数量并写入历史记录。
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
</style>
