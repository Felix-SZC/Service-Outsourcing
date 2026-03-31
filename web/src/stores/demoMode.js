import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

/** 代码配置区：运行时不提供前端切换入口 */
const DEMO_MODE = 'preset' // 可选：'real' | 'preset'
const SHOW_MODE_HINT = true // 控制首页是否显示模式提示文案
const VALID_MODES = ['real', 'preset']

export const useDemoModeStore = defineStore('demoMode', () => {
  const mode = ref(VALID_MODES.includes(DEMO_MODE) ? DEMO_MODE : 'preset')
  const showModeHint = ref(SHOW_MODE_HINT)

  function setMode(m) {
    // 仅允许代码内部调用，且做合法值保护
    if (VALID_MODES.includes(m)) {
      mode.value = m
    }
  }

  const isRealModel = () => mode.value === 'real'
  const modeLabel = computed(() => (mode.value === 'real' ? '真实模型处理' : '预输出演示模式'))

  return { mode, showModeHint, modeLabel, setMode, isRealModel }
})
