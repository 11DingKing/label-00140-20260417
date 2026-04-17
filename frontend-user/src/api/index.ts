import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const http = axios.create({
  baseURL: '/api',
  timeout: 120000,
  headers: {
    'Content-Type': 'application/json; charset=utf-8',
  },
})

http.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

http.interceptors.response.use(
  (response) => {
    const data = response.data
    if (data && (data.code === 401 || data.code === 422)) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user_info')
      ElMessage.error(data.message || '登录已过期，请重新登录')
      router.push('/login')
      return Promise.reject(new Error('未授权'))
    }
    return data
  },
  (error) => {
    if (error.response) {
      const status = error.response.status
      if (status === 401 || status === 422) {
        const isLoginPage = router.currentRoute.value.path === '/login'
        localStorage.removeItem('access_token')
        localStorage.removeItem('user_info')
        if (!isLoginPage) {
          ElMessage.error(error.response?.data?.message || '登录已过期，请重新登录')
          router.push('/login')
        }
      } else if (status === 413) {
        ElMessage.error('上传文件过大')
      } else if (status === 429) {
        ElMessage.error('请求过于频繁，请稍后再试')
      } else {
        ElMessage.error(error.response.data?.message || '网络请求失败')
      }
    } else {
      ElMessage.error('网络连接失败，请检查网络')
    }
    return Promise.reject(error)
  }
)

export default http
