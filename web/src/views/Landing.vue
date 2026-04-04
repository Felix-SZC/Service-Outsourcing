<template>
  <div class="landing-page">
    <section class="hero" aria-label="首页首屏">
      <div class="landing-bg" aria-hidden="true" />

      <header class="top-bar">
        <p class="slogan">
          智瞰苍穹，实时感知——共筑低空航拍智能分析新生态
        </p>
      </header>

      <main class="main">
        <div class="main-inner">
          <div class="hero-left">
            <div class="copy">
              <div class="title-composite">
                <h1 class="title">
                  <span class="title-inner">凌云智感</span>
                </h1>
                <p class="subtitle">——实时航拍智能分析系统</p>
              </div>
              <router-link class="cta" to="/login">
                <el-icon class="cta-icon"><Right /></el-icon>
                立即登录
              </router-link>
            </div>
          </div>
          <div class="hero-right" aria-hidden="true" />
        </div>
      </main>

      <button type="button" class="scroll-hint" aria-label="向下滚动浏览更多" @click="scrollToContent">
        <span class="scroll-text">向下滑动</span>
        <el-icon class="scroll-icon"><ArrowDown /></el-icon>
      </button>
    </section>

    <div ref="contentRef" class="below-fold">
      <SystemIntroduction />
      <UsageFlow />
      <FaqSection />
      <FeedbackSection />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Right, ArrowDown } from '@element-plus/icons-vue'
import SystemIntroduction from '@/components/landing/SystemIntroduction.vue'
import UsageFlow from '@/components/landing/UsageFlow.vue'
import FaqSection from '@/components/landing/FaqSection.vue'
import FeedbackSection from '@/components/landing/FeedbackSection.vue'

const contentRef = ref(null)

function scrollToContent() {
  contentRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
</script>

<style scoped lang="scss">
.landing-page {
  min-height: 100vh;
  background: #0a1628;
}

.hero {
  --landing-bg-image: url('/landing-bg.jpg');
  --landing-bg-position: 62% center;
  --landing-bg-size: cover;
  min-height: 100vh;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  color: #f8fafc;
  background: #0a1628;
}

.landing-bg {
  position: absolute;
  inset: 0;
  z-index: 0;
  background-image: linear-gradient(
      90deg,
      rgba(4, 18, 42, 0.9) 0%, 
      rgba(6, 24, 52, 0.6) 35%,
      rgba(8, 30, 58, 0.2) 65%,
      transparent 100%
    ),
    var(--landing-bg-image);
  background-size: var(--landing-bg-size);
  background-position: var(--landing-bg-position);
  background-repeat: no-repeat;
}

.top-bar {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 14px 20px;
  background: rgba(10, 22, 40, 0.5);
  backdrop-filter: blur(10px);
  border-top: 2px solid #0ea5e9;
}

.slogan {
  margin: 0;
  font-size: 1.05rem;
  font-weight: 500;
  letter-spacing: 0.08em;
  color: #fff;
}

.main {
  position: relative;
  z-index: 2;
  flex: 1;
  display: flex;
  width: 100%;
}

.main-inner {
  flex: 1;
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  width: 100%;
  max-width: 1920px;
  margin: 0 auto;
}

.hero-left {
  display: flex;
  align-items: center;
  /* 💡 稍微往左来点：将 clamp 的值调小 */
  padding-left: clamp(40px, 8vw, 120px); 
}

.copy {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.title-composite {
  position: relative;
  display: inline-block;
}

.title-inner {
  display: block;
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
  font-size: clamp(4.5rem, 8.5vw, 6.5rem); 
  font-weight: 900;
  letter-spacing: 0.18em;
  line-height: 1;
  background: linear-gradient(180deg, #ffffff 10%, #bae6fd 50%, #38bdf8 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 4px 10px rgba(0, 0, 0, 0.5)) 
          drop-shadow(0 0 35px rgba(14, 165, 233, 0.3));
}

.subtitle {
  font-size: clamp(1.2rem, 2.2vw, 1.6rem); 
  font-weight: 300;
  letter-spacing: 0.2em;
  color: rgba(255, 255, 255, 0.85);
  position: absolute;
  right: -5%; /* 💡 配合左移，稍微收回副标题的溢出距离 */
  bottom: -1.4rem;
  margin: 0;
  white-space: nowrap;
  text-shadow: 0 2px 10px rgba(0,0,0,0.8);
}

.cta {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  /* 💡 保持下移距离 */
  margin-top: 6rem; 
  padding: 18px 48px;
  border-radius: 50px;
  font-size: 1.15rem;
  font-weight: 600;
  color: #fff;
  text-decoration: none;
  background: linear-gradient(135deg, #38bdf8 0%, #0284c7 100%);
  box-shadow: 0 10px 30px rgba(2, 132, 199, 0.4);
  transition: all 0.3s ease;

  &:hover {
    transform: translateY(-3px) scale(1.05);
    box-shadow: 0 15px 40px rgba(2, 132, 199, 0.6);
    filter: brightness(1.1);
  }
}

.scroll-hint {
  position: relative;
  z-index: 2;
  align-self: center;
  margin-bottom: 30px;
  display: flex;
  flex-direction: column;
  align-items: center;
  background: transparent;
  border: none;
  color: rgba(255,255,255,0.6);
  cursor: pointer;
  animation: float 2s infinite ease-in-out;
  
  .scroll-text {
    font-size: 0.85rem;
    letter-spacing: 2px;
    margin-bottom: 8px;
  }
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(10px); }
}

@media (max-width: 1024px) {
  .hero-left {
    padding-left: 30px;
  }
  .subtitle {
    right: 0;
    bottom: -2.2rem;
  }
}

@media (max-width: 768px) {
  .hero-left {
    padding-left: 0;
    justify-content: center;
    align-items: center;
  }
  .title-composite {
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .subtitle {
    position: static;
    margin-top: 10px;
    font-size: 1.1rem;
  }
  .cta {
    margin-top: 3.5rem;
  }
}
</style>