<template>
  <section class="reveal">
    <header class="panel page-head">
      <h1 class="page-title brand-font">个人中心</h1>
      <p class="page-subtitle">维护个人资料、联系方式和登录密码。</p>
    </header>

    <div class="layout">
      <article class="panel block">
        <h3>基础信息</h3>
        <el-form :model="profileForm" label-position="top" class="form-grid" @submit.prevent>
          <el-form-item label="姓名">
            <el-input v-model.trim="profileForm.first_name" placeholder="请输入姓名" />
          </el-form-item>
          <el-form-item label="邮箱">
            <el-input v-model.trim="profileForm.email" placeholder="请输入邮箱" />
          </el-form-item>
          <el-form-item label="联系电话">
            <el-input v-model.trim="profileForm.phone" placeholder="请输入联系电话" />
          </el-form-item>
          <el-form-item label="性别">
            <PrettySelect v-model="profileForm.gender" placeholder="请选择性别">
              <el-option label="未知" value="unknown" />
              <el-option label="男" value="male" />
              <el-option label="女" value="female" />
            </PrettySelect>
          </el-form-item>
          <el-form-item label="出生日期">
            <el-date-picker
              v-model="profileForm.birth_date"
              type="date"
              value-format="YYYY-MM-DD"
              placeholder="请选择出生日期"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveProfile">保存资料</el-button>
          </el-form-item>
        </el-form>
      </article>

      <article class="panel block">
        <h3>修改密码</h3>
        <el-form :model="passwordForm" label-position="top" class="form-grid" @submit.prevent>
          <el-form-item label="原密码">
            <el-input v-model="passwordForm.old_password" type="password" show-password placeholder="请输入原密码" />
          </el-form-item>
          <el-form-item label="新密码">
            <el-input v-model="passwordForm.new_password" type="password" show-password placeholder="请输入新密码" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="changePassword">更新密码</el-button>
          </el-form-item>
        </el-form>
      </article>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive } from 'vue'
import { ElMessage } from 'element-plus'

import PrettySelect from '../components/PrettySelect.vue'
import { useAuthStore } from '../stores/auth'
import api from '../utils/api'
import { passwordSchema } from '../utils/validators'

const authStore = useAuthStore()

const profileForm = reactive({
  first_name: '',
  email: '',
  phone: '',
  gender: 'unknown',
  birth_date: '',
})

const passwordForm = reactive({
  old_password: '',
  new_password: '',
})

async function loadProfile() {
  try {
    const { data } = await api.get('/users/auth/me/')
    profileForm.first_name = data.first_name || ''
    profileForm.email = data.email || ''
    profileForm.phone = data.phone || ''
    profileForm.gender = data.gender || 'unknown'
    profileForm.birth_date = data.birth_date || ''
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '资料加载失败')
  }
}

async function saveProfile() {
  try {
    await api.patch('/users/auth/me/', profileForm)
    await authStore.fetchMe()
    ElMessage.success('资料已保存')
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '保存失败')
  }
}

async function changePassword() {
  try {
    await passwordSchema.validate(passwordForm)
    await api.post('/users/auth/change-password/', passwordForm)
    passwordForm.old_password = ''
    passwordForm.new_password = ''
    ElMessage.success('密码修改成功，请重新登录')
    await authStore.logout()
    window.location.href = '/login'
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || error?.message || '密码修改失败')
  }
}

onMounted(loadProfile)
</script>

<style scoped>
.page-head {
  padding: 22px;
  margin-bottom: 14px;
}

.layout {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.block {
  padding: 16px;
}

.block h3 {
  margin: 0 0 12px;
  color: #1d4d3f;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 8px;
}

@media (max-width: 920px) {
  .layout {
    grid-template-columns: 1fr;
  }
}
</style>
