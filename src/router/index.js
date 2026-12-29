import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/login', component: () => import('../views/Login.vue') },
  { path: '/', redirect: '/login' },
  { path: '/patient', component: () => import('../views/PatientHome.vue'), meta: { role: 1 } },
  { path: '/doctor', component: () => import('../views/DoctorHome.vue'), meta: { role: 2 } },
  { path: '/admin', component: () => import('../views/AdminHome.vue'), meta: { role: 3 } }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to) => {
  if (to.path === '/login') return true
  const user = JSON.parse(localStorage.getItem('yyy_user') || 'null')
  if (!user?.token) return '/login'
  if (to.meta.role && user.role !== to.meta.role) {
    return ({ 1: '/patient', 2: '/doctor', 3: '/admin' })[user.role] || '/login'
  }
  return true
})

export default router
