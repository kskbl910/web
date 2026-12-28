import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from './router'

const http = axios.create({ baseURL: '/api', timeout: 15000 })

http.interceptors.request.use(config => {
  const user = JSON.parse(localStorage.getItem('yyy_user') || 'null')
  if (user?.token) config.headers.Authorization = `Bearer ${user.token}`
  if (config.method === 'post' && config.url?.includes('/appointments') && !config.headers['Idempotency-Key']) {
    config.headers['Idempotency-Key'] = crypto.randomUUID()
  }
  return config
})

http.interceptors.response.use(resp => {
  const body = resp.data
  if (body && typeof body === 'object' && 'code' in body) {
    if (body.code === 0) return body.data
    ElMessage.error(body.message || '请求失败')
    return Promise.reject(body)
  }
  return body
}, err => {
  const status = err.response?.status
  const msg = err.response?.data?.message || err.message
  if (status === 401) {
    localStorage.removeItem('yyy_user')
    if (router.currentRoute.value.path !== '/login') router.push('/login')
  }
  ElMessage.error(msg || '网络异常')
  return Promise.reject(err)
})

export default http
