import { createRouter, createWebHistory } from 'vue-router'

import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/LoginView.vue'),
    meta: { guestOnly: true },
  },
  {
    path: '/',
    redirect: '/dashboard',
  },
  {
    path: '/dashboard',
    name: 'dashboard',
    component: () => import('../views/DashboardView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/admin',
    name: 'admin',
    component: () => import('../views/AdminView.vue'),
    meta: { requiresAuth: true, roles: ['super_admin', 'academic_admin'] },
  },
  {
    path: '/teacher',
    name: 'teacher',
    component: () => import('../views/TeacherView.vue'),
    meta: { requiresAuth: true, roles: ['teacher'] },
  },
  {
    path: '/student',
    name: 'student',
    component: () => import('../views/StudentView.vue'),
    meta: { requiresAuth: true, roles: ['student'] },
  },
  {
    path: '/counselor',
    name: 'counselor',
    component: () => import('../views/CounselorView.vue'),
    meta: { requiresAuth: true, roles: ['counselor'] },
  },
  {
    path: '/profile',
    name: 'profile',
    component: () => import('../views/ProfileView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('../views/NotFound.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  const requiresAuth = to.meta.requiresAuth
  const guestOnly = to.meta.guestOnly
  const roles = to.meta.roles || []

  if (requiresAuth && !authStore.isLoggedIn) {
    next('/login')
    return
  }

  if (guestOnly && authStore.isLoggedIn) {
    next(authStore.landingRoute())
    return
  }

  if (roles.length > 0 && !roles.includes(authStore.role)) {
    next('/dashboard')
    return
  }

  next()
})

export default router
