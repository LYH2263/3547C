<template>
  <section class="login-page reveal">
    <div class="login-grid">
      <article class="intro panel">
        <h1 class="brand-font">高校教务管理系统</h1>
        <p>
          覆盖院系、专业、课程、排课、选课、成绩与权限配置。统一流程、结构化数据、全程留痕。
        </p>
        <ul>
          <li>角色分层：超级管理员 / 教务管理员 / 教师 / 学生 / 辅导员</li>
          <li>排课冲突检测与成绩审核链路</li>
          <li>按学期课表、选课、成绩分析与导出</li>
        </ul>
      </article>

      <article class="form-card panel">
        <h2 class="section-title brand-font">登录系统</h2>
        <p class="hint">请输入账号与密码进行身份验证</p>

        <div class="demo-accounts">
          <p class="demo-title">测试账号（点击一键填充）</p>
          <div class="demo-list">
            <button
              v-for="account in demoAccounts"
              :key="account.username"
              type="button"
              class="demo-item"
              @click="fillAccount(account)"
            >
              <span class="demo-role">{{ account.label }}</span>
              <span class="demo-credential">{{ account.username }} / {{ account.password }}</span>
            </button>
          </div>
        </div>

        <el-form :model="form" label-position="top" @submit.prevent="submit">
          <el-form-item label="用户名">
            <el-input v-model.trim="form.username" placeholder="请输入用户名" />
          </el-form-item>

          <el-form-item label="密码">
            <el-input v-model="form.password" type="password" show-password placeholder="请输入密码" />
          </el-form-item>

          <el-form-item>
            <el-checkbox v-model="form.remember_me">记住登录状态</el-checkbox>
          </el-form-item>

          <el-button type="primary" :loading="submitting" class="submit-btn" @click="submit">登录</el-button>
        </el-form>
      </article>
    </div>
  </section>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'
import { loginSchema } from '../utils/validators'

const router = useRouter()
const authStore = useAuthStore()

const submitting = ref(false)
const form = reactive({
  username: '',
  password: '',
  remember_me: true,
})

const demoAccounts = [
  { label: '超级管理员', username: 'admin', password: 'Admin@123456' },
  { label: '教务管理员', username: 'jiaowu', password: 'Jiaowu@123456' },
  { label: '教师', username: 'teacher01', password: 'Teacher@123456' },
  { label: '学生', username: 'student01', password: 'Student@123456' },
  { label: '辅导员', username: 'counselor01', password: 'Counselor@123456' },
]

function fillAccount(account) {
  form.username = account.username
  form.password = account.password
}

async function submit() {
  if (submitting.value) {
    return
  }

  try {
    submitting.value = true
    await loginSchema.validate(form)
    await authStore.login(form)
    ElMessage.success('登录成功')
    router.push(authStore.landingRoute())
  } catch (error) {
    const message = error?.response?.data?.detail || error?.message || '登录失败，请检查输入'
    ElMessage.error(message)
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.login-page {
  padding-top: 40px;
}

.login-grid {
  display: grid;
  grid-template-columns: 1.1fr 0.9fr;
  gap: 20px;
}

.intro,
.form-card {
  padding: 28px;
}

.intro h1 {
  margin: 0;
  font-size: 46px;
  color: #144a39;
}

.intro p {
  color: #355e52;
  margin: 16px 0;
  line-height: 1.7;
}

.intro ul {
  margin: 0;
  padding-left: 20px;
  color: #2d564a;
  display: grid;
  gap: 10px;
}

.hint {
  margin: 6px 0 14px;
  color: var(--text-muted);
}

.demo-accounts {
  margin-bottom: 18px;
  padding: 12px 14px;
  border: 1px dashed var(--line);
  border-radius: 12px;
  background: rgba(30, 123, 96, 0.04);
}

.demo-title {
  margin: 0 0 10px;
  font-size: 13px;
  color: var(--text-muted);
}

.demo-list {
  display: grid;
  gap: 8px;
}

.demo-item {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  width: 100%;
  padding: 8px 12px;
  border: 1px solid var(--line);
  border-radius: 10px;
  background: var(--surface);
  color: var(--text-main);
  font-family: inherit;
  font-size: 13px;
  text-align: left;
  cursor: pointer;
  transition: border-color 0.2s, background-color 0.2s;
}

.demo-item:hover {
  border-color: var(--accent-soft);
  background: rgba(30, 123, 96, 0.08);
}

.demo-role {
  min-width: 72px;
  font-weight: 500;
  color: var(--accent);
}

.demo-credential {
  color: var(--text-muted);
  font-size: 12px;
}

.submit-btn {
  width: 100%;
  margin-top: 6px;
}

@media (max-width: 920px) {
  .login-grid {
    grid-template-columns: 1fr;
  }

  .intro h1 {
    font-size: 36px;
  }
}
</style>
