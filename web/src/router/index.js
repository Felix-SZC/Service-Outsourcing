import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ElMessage } from 'element-plus'

const routes = [
  {
    path: '/welcome',
    name: 'Welcome',
    component: () => import('@/views/Landing.vue'),
    meta: { public: true, title: '欢迎' },
  },
  {
    path: '/privacy',
    name: 'Privacy',
    component: () => import('@/views/Privacy.vue'),
    meta: { public: true, title: '隐私协议' },
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { public: true, title: '登录' },
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { public: true, title: '注册' },
  },
  {
    path: '/admin/login',
    name: 'AdminLogin',
    component: () => import('@/views/AdminLogin.vue'),
    meta: { public: true, title: '管理员登录' },
  },
  {
    path: '/admin',
    component: () => import('@/layouts/AdminLayout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: '',
        redirect: '/admin/users',
      },
      {
        path: 'users',
        name: 'AdminUsers',
        component: () => import('@/views/admin/AdminUsers.vue'),
        meta: { title: '用户管理' },
      },
      {
        path: 'tasks',
        name: 'AdminTasks',
        component: () => import('@/views/admin/AdminTasks.vue'),
        meta: { title: '数据处理' },
      },
      {
        path: 'feedback',
        name: 'AdminFeedback',
        component: () => import('@/views/admin/AdminFeedback.vue'),
        meta: { title: '反馈管理' },
      },
    ],
  },
  {
    path: '/',
    redirect: '/welcome',
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue'),
    meta: { requiresAuth: true, title: '首页' },
  },
  {
    path: '/about-us',
    name: 'AboutUs',
    component: () => import('@/views/AboutUs.vue'),
    meta: { requiresAuth: true, title: '关于我们' },
  },
  {
    path: '/about-model',
    name: 'AboutModel',
    component: () => import('@/views/AboutModel.vue'),
    meta: { requiresAuth: true, title: '关于模型' },
  },
  {
    path: '/usage',
    name: 'Usage',
    component: () => import('@/views/UsageGuide.vue'),
    meta: { requiresAuth: true, title: '使用方法' },
  },
  {
    path: '/history',
    name: 'History',
    component: () => import('@/views/HistoryPage.vue'),
    meta: { requiresAuth: true, title: '历史记录' },
  },
  {
    path: '/admin/login-stats',
    name: 'AdminLoginStats',
    component: () => import('@/views/AdminLoginStats.vue'),
    meta: { requiresAuth: true, requiresAdmin: true, title: '用户登录统计' },
  },
  {
    path: '/offline',
    name: 'OfflineAnalysis',
    component: () => import('@/views/OfflineAnalysis.vue'),
    meta: { requiresAuth: true, title: '离线智能分析' },
  },
  { path: '/batch', redirect: '/offline' },
  {
    path: '/realtime',
    name: 'RealtimeMonitor',
    component: () => import('@/views/RealtimeMonitor.vue'),
    meta: { requiresAuth: true, title: '实时监控预警' },
  },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const user = useUserStore()
  document.title = to.meta.title
    ? `${to.meta.title} · 凌云智感`
    : '凌云智感 - 实时航拍智能分析系统'

  if (
    to.meta.public &&
    user.isLoggedIn &&
    (to.name === 'Login' || to.name === 'Register' || to.name === 'AdminLogin')
  ) {
    next({ path: user.isAdmin ? '/admin/users' : '/dashboard' })
    return
  }

  if (to.name === 'Welcome' && user.isLoggedIn) {
    next({ path: user.isAdmin ? '/admin/users' : '/dashboard' })
    return
  }

  if (to.meta.public) {
    next()
    return
  }
  if (to.meta.requiresAuth && !user.isLoggedIn) {
    next({ name: 'Welcome', query: { redirect: to.fullPath } })
    return
  }
  if (to.meta.requiresAdmin && !user.isAdmin) {
    ElMessage.error('您没有权限访问此页面')
    next({ path: '/dashboard' })
    return
  }
  next()
})

export default router
