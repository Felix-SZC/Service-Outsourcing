import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

const TOKEN_KEY = 'lingyun_token'
const USER_INFO_KEY = 'lingyun_user_info'
const ALL_USERS_KEY = 'lingyun_all_users'

export const useUserStore = defineStore('user', () => {
  // --- State ---
  const token = ref(localStorage.getItem(TOKEN_KEY) || '')
  const profile = ref(JSON.parse(localStorage.getItem(USER_INFO_KEY) || 'null'))
  
  // 从 localStorage 加载所有用户，如果没有则初始化一个空数组
  const users = ref(JSON.parse(localStorage.getItem(ALL_USERS_KEY) || '[]'))

  // --- Getters ---
  const isLoggedIn = computed(() => Boolean(token.value))
  const isAdmin = computed(() => profile.value?.role === 'admin')

  // --- Actions ---

  // 保存所有用户列表到 localStorage
  function persistUsers() {
    localStorage.setItem(ALL_USERS_KEY, JSON.stringify(users.value))
  }

  // 用户注册
  function register(payload) {
    const { username, password } = payload
    const existingUser = users.value.find(u => u.username === username)

    if (existingUser) {
      return { success: false, message: '用户名已存在' }
    }

    const newUser = {
      id: users.value.length + 1001,
      username,
      password, // 注意：在真实应用中，密码应该被加密存储
      registrationDate: new Date().toISOString().split('T')[0] + ' ' + new Date().toTimeString().split(' ')[0],
    }

    users.value.push(newUser)
    persistUsers()
    return { success: true, message: '注册成功' }
  }

  // 用户登录
  function login(payload) {
    const { username, password } = payload

    // 管理员登录是硬编码的，不走用户列表
    if (payload.role === 'admin') {
      if (username === 'admin' && password === 'admin') {
        token.value = 'admin-token-' + Date.now()
        profile.value = { username: '管理员', role: 'admin' }
        localStorage.setItem(TOKEN_KEY, token.value)
        localStorage.setItem(USER_INFO_KEY, JSON.stringify(profile.value))
        return { success: true }
      } else {
        return { success: false, message: '账号或密码错误' }
      }
    }

    // 普通用户登录
    const user = users.value.find(u => u.username === username && u.password === password)

    if (user) {
      token.value = `user-token-${user.id}-${Date.now()}`
      profile.value = { username: user.username, role: 'user' }
      localStorage.setItem(TOKEN_KEY, token.value)
      localStorage.setItem(USER_INFO_KEY, JSON.stringify(profile.value))
      return { success: true }
    } else {
      return { success: false, message: '用户名或密码不正确' }
    }
  }
  
  // 用户登出
  function logout() {
    token.value = ''
    profile.value = null
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_INFO_KEY)
  }

  return { 
    token, 
    profile, 
    users, // 导出用户列表给管理员页面使用
    isLoggedIn, 
    isAdmin, 
    register,
    login, 
    logout 
  }
})