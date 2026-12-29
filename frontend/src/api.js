import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from './router'

const http = axios.create({ baseURL: '/api', timeout: 15000 })

// 兼容非安全上下文：通过 http://局域网IP 访问时 crypto.randomUUID 可能不可用，
// 改用 crypto.getRandomValues 生成 RFC4122 v4 UUID，并保留 Math.random 兜底。
function uuid() {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID()
  }
  const bytes = new Uint8Array(16)
  if (typeof crypto !== 'undefined' && typeof crypto.getRandomValues === 'function') {
    crypto.getRandomValues(bytes)
  } else {
    for (let i = 0; i < 16; i++) bytes[i] = Math.floor(Math.random() * 256)
  }
  bytes[6] = (bytes[6] & 0x0f) | 0x40
  bytes[8] = (bytes[8] & 0x3f) | 0x80
  const hex = Array.from(bytes, b => b.toString(16).padStart(2, '0'))
  return `${hex.slice(0, 4).join('')}-${hex.slice(4, 6).join('')}-${hex.slice(6, 8).join('')}-${hex.slice(8, 10).join('')}-${hex.slice(10, 16).join('')}`
}

http.interceptors.request.use(config => {
  const user = JSON.parse(localStorage.getItem('yyy_user') || 'null')
  if (user?.token) config.headers.Authorization = `Bearer ${user.token}`
  if (config.method === 'post' && config.url?.includes('/appointments') && !config.headers['Idempotency-Key']) {
    config.headers['Idempotency-Key'] = uuid()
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
