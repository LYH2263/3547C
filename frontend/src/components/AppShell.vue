<template>
  <div class="shell-root">
    <header class="topbar">
      <div class="topbar-inner">
        <button class="brand" type="button" @click="go('/dashboard')">
          <span class="brand-eyebrow">CAMPUS ACADEMIC GRID</span>
          <strong class="brand-font">高校教务管理系统</strong>
        </button>

        <nav v-if="authStore.isLoggedIn" class="nav-list" aria-label="主导航">
          <button
            v-for="item in navItems"
            :key="item.path"
            type="button"
            class="nav-item"
            :class="{ active: isActive(item.path) }"
            @click="go(item.path)"
          >
            {{ item.label }}
          </button>
        </nav>

        <div class="actions">
          <template v-if="authStore.isLoggedIn">
            <el-tag class="role-tag" effect="light">{{ roleLabel }}</el-tag>
            <el-button class="name-btn" text @click="go('/profile')">{{ authStore.displayName || '个人中心' }}</el-button>
            <el-button type="danger" plain @click="logout">退出</el-button>
          </template>
          <template v-else>
            <el-button type="primary" @click="go('/login')">登录</el-button>
          </template>
        </div>
      </div>
    </header>

    <main class="page-wrap">
      <slot />
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const roleLabelMap = {
  super_admin: '超级管理员',
  academic_admin: '教务管理员',
  teacher: '教师',
  student: '学生',
  counselor: '辅导员',
}

const roleLabel = computed(() => roleLabelMap[authStore.role] || '访客')

const navItems = computed(() => {
  if (!authStore.isLoggedIn) {
    return []
  }

  const common = [
    { path: '/dashboard', label: '概览' },
    { path: '/profile', label: '个人中心' },
  ]

  if (['super_admin', 'academic_admin'].includes(authStore.role)) {
    return [{ path: '/admin', label: '教务管理' }, ...common]
  }
  if (authStore.role === 'teacher') {
    return [{ path: '/teacher', label: '授课中心' }, ...common]
  }
  if (authStore.role === 'student') {
    return [{ path: '/student', label: '学生中心' }, ...common]
  }
  if (authStore.role === 'counselor') {
    return [{ path: '/counselor', label: '辅导员中心' }, ...common]
  }
  return common
})

function go(path) {
  if (route.path !== path) {
    router.push(path)
  }
}

function isActive(path) {
  return route.path.startsWith(path)
}

async function logout() {
  await authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.shell-root {
  min-height: 100vh;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 40;
  backdrop-filter: blur(16px);
  background: linear-gradient(120deg, rgba(255, 255, 255, 0.84), rgba(233, 245, 239, 0.86));
  border-bottom: 1px solid rgba(33, 93, 72, 0.2);
}

.topbar-inner {
  max-width: 1240px;
  margin: 0 auto;
  padding: 14px 20px;
  display: flex;
  align-items: center;
  gap: 18px;
}

.brand {
  border: 0;
  background: transparent;
  display: flex;
  flex-direction: column;
  text-align: left;
  cursor: pointer;
  color: #10382d;
}

.brand-eyebrow {
  font-size: 11px;
  letter-spacing: 0.16em;
  color: #356c5b;
}

.brand strong {
  font-size: 30px;
  line-height: 1.1;
}

.nav-list {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-left: auto;
}

.nav-item {
  border: 1px solid transparent;
  background: rgba(255, 255, 255, 0.68);
  border-radius: 999px;
  color: #185546;
  padding: 8px 14px;
  cursor: pointer;
  transition: all 0.25s ease;
}

.nav-item:hover {
  transform: translateY(-1px);
  border-color: rgba(38, 118, 92, 0.35);
}

.nav-item.active {
  color: #fff;
  background: linear-gradient(120deg, #1f8566, #2ea27f);
  box-shadow: 0 12px 22px rgba(27, 106, 82, 0.24);
}

.actions {
  margin-left: auto;
  display: flex;
  gap: 8px;
  align-items: center;
}

.role-tag {
  border-color: rgba(40, 118, 94, 0.38);
  color: #1b6a52;
  background: rgba(231, 247, 240, 0.95);
}

.name-btn {
  color: #225f50;
}

.page-wrap {
  max-width: 1240px;
  margin: 0 auto;
  padding: 24px 20px 36px;
}

@media (max-width: 960px) {
  .topbar-inner {
    flex-wrap: wrap;
  }

  .nav-list {
    width: 100%;
    order: 3;
    margin-left: 0;
  }

  .actions {
    margin-left: 0;
  }

  .brand strong {
    font-size: 24px;
  }
}
</style>
