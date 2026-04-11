<template>
  <div class="privacy-page">
    <div class="privacy-inner">
      <header class="head">
        <h1 class="doc-title">《凌云智感——实时航拍智能分析系统用户隐私保护协议》</h1>
        <p class="meta">欢迎使用本系统。请您在使用前仔细阅读以下条款；您勾选同意或继续使用，即视为已阅读并接受本协议。</p>
      </header>

      <article class="body">
        <section>
          <h2>一、信息收集与使用</h2>
          <p>
            在您使用本系统过程中，我们遵循「最小必要」原则，在合法、正当的范围内收集与处理以下信息：
          </p>
          <ul>
            <li>
              <strong>业务与身份数据：</strong>为完成身份校验与提供分析服务，我们可能收集您的账号标识（如用户名）、角色类型，以及您主动上传的图片、视频与视频流元数据，并据此生成目标检测结果与可视化信息。
            </li>
            <li>
              <strong>日志与安全运维：</strong>为保障服务稳定及防范系统风险，我们可能收集操作记录、访问时间、IP 地址等技术信息。
            </li>
            <li>
              <strong>数据脱敏应用：</strong>在无法识别您特定身份的前提下，我们可能将统计数据用于模型迭代、算法评测或行业分析。未经您同意，我们不会将您的个人信息出售或用于无关的营销目的。
            </li>
          </ul>
        </section>

        <section>
          <h2>二、信息保护与分享</h2>
          <p>
            我们采取符合业界惯例的安全策略（如加密传输、访问鉴权、最小权限原则等）以保护您的数据安全。除下列情形外，我们不会向第三方共享您的信息：
          </p>
          <ul>
            <li><strong>法律法规要求：</strong>根据司法或监管等有权机关的合法要求提供必要信息。</li>
            <li><strong>经您明确同意或授权的其他情形。</strong></li>
          </ul>
          <p>请您理解，任何安全措施都无法承诺绝对安全，请您妥善保管账号密码。</p>
        </section>

        <section>
          <h2>三、用户权利与免责声明</h2>
          <ul>
            <li>
              <strong>您的权利：</strong>在适用法律允许范围内，您享有查阅、更正、删除个人信息，或撤回对特定处理活动同意的权利。
            </li>
            <li>
              <strong>免责声明：</strong>因您保管不善或遭受第三方攻击造成的直接或间接损失，运营方在履行合理安全义务后不承担责任；本系统分析结果仅供辅助参考，涉及安全执法、设施巡检等重大事项，应以现场规范及有权机关认定为准。
            </li>
          </ul>
          <p>
            我们可能适时修订本协议并在本页面公示，继续使用即视为接受修订。
          </p>
        </section>

        <footer class="foot">
          <p class="thanks">感谢您信任并使用凌云智感——实时航拍智能分析系统。</p>
          <router-link class="close-btn" to="/login">返回并关闭</router-link>
        </footer>
      </article>
    </div>
  </div>
</template>

<script setup>
</script>

<style scoped lang="scss">
.privacy-page {
  min-height: 100vh;
  padding: 32px 16px 48px;
  background: linear-gradient(145deg, #93c5fd 0%, #bfdbfe 40%, #e0f2fe 100%);
}
.privacy-inner {
  max-width: 820px;
  margin: 0 auto;
  background: #fff;
  border-radius: 16px;
  padding: 28px 32px 40px;
  box-shadow: 0 12px 40px rgba(15, 76, 129, 0.12);
}
.head {
  border-bottom: 1px solid #e2e8f0;
  padding-bottom: 20px;
  margin-bottom: 24px;
}
.doc-title {
  margin: 0 0 12px;
  font-size: clamp(1.05rem, 2.5vw, 1.35rem);
  font-weight: 800;
  color: #0f172a;
  line-height: 1.45;
  text-align: center;
}
.meta {
  margin: 0 0 14px;
  font-size: 0.88rem;
  line-height: 1.65;
  color: #64748b;
  text-align: center;
}
.back {
  display: inline-block;
  font-size: 0.9rem;
  color: #0284c7;
  text-decoration: none;
  &:hover {
    text-decoration: underline;
  }
}
.body {
  color: #334155;
  font-size: 0.92rem;
  line-height: 1.8;
}
section {
  margin-bottom: 22px;
}
h2 {
  margin: 0 0 10px;
  font-size: 1.05rem;
  font-weight: 800;
  color: #0c4a6e;
}
p {
  margin: 0 0 10px;
}
ul {
  margin: 0 0 12px;
  padding-left: 1.25rem;
}
li {
  margin-bottom: 8px;
}
li strong {
  color: #0f172a;
}

.foot {
  margin-top: 28px;
  padding-top: 20px;
  border-top: 1px solid #e2e8f0;
  text-align: center;
}
.effective {
  margin: 0 0 8px;
  font-size: 0.9rem;
  color: #475569;
}
.thanks {
  margin: 0 0 20px;
  font-size: 0.88rem;
  color: #64748b;
}
.close-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 120px;
  padding: 10px 28px;
  border-radius: 8px;
  font-size: 0.95rem;
  font-weight: 600;
  color: #fff;
  text-decoration: none;
  background: linear-gradient(180deg, #0284c7 0%, #0369a1 100%);
  box-shadow: 0 4px 14px rgba(2, 132, 199, 0.35);
  transition: transform 0.15s ease, box-shadow 0.15s ease;
  &:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 18px rgba(2, 132, 199, 0.45);
    color: #fff;
  }
}
</style>
