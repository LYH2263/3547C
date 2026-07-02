<template>
  <section class="reveal">
    <header class="hero panel">
      <h1 class="page-title brand-font">教务运行总览</h1>
      <p class="page-subtitle">实时同步课程、排课、成绩与权限配置状态，按角色进入业务中心处理任务。</p>
    </header>

    <div class="cards">
      <article class="stat panel" v-for="item in statCards" :key="item.label">
        <h3>{{ item.label }}</h3>
        <strong>{{ item.value }}</strong>
      </article>
    </div>

    <section class="actions panel">
      <h2 class="section-title brand-font">快速入口</h2>
      <div class="quick-grid">
        <button v-for="entry in quickEntries" :key="entry.path" class="quick-item" @click="go(entry.path)">
          <strong>{{ entry.title }}</strong>
          <span>{{ entry.desc }}</span>
        </button>
      </div>
    </section>
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

import api from '../utils/api'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const stats = ref({})

const statCards = computed(() => {
  const source = stats.value
  return [
    { label: '院系总数', value: source.department_count ?? 0 },
    { label: '课程总数', value: source.course_count ?? 0 },
    { label: '学生总数', value: source.student_count ?? 0 },
    { label: '待审成绩', value: source.pending_grade_count ?? 0 },
  ]
})

const quickEntries = computed(() => {
  if (['super_admin', 'academic_admin'].includes(authStore.role)) {
    return [
      { path: '/admin', title: '教务管理台', desc: '维护院系专业、课程排课与成绩审核' },
      { path: '/profile', title: '个人中心', desc: '更新联系方式与密码' },
    ]
  }
  if (authStore.role === 'teacher') {
    return [
      { path: '/teacher', title: '授课中心', desc: '查看课表、录入成绩、维护考勤与资料' },
      { path: '/profile', title: '个人中心', desc: '维护个人信息与密码' },
    ]
  }
  if (authStore.role === 'student') {
    return [
      { path: '/student', title: '学生中心', desc: '选课退课、课表查询、成绩查看分析' },
      { path: '/profile', title: '个人中心', desc: '维护联系方式与密码' },
    ]
  }
  if (authStore.role === 'counselor') {
    return [
      { path: '/counselor', title: '辅导员中心', desc: '查看班级名单、课表和成绩情况' },
      { path: '/profile', title: '个人中心', desc: '维护联系方式与密码' },
    ]
  }
  return [{ path: '/profile', title: '个人中心', desc: '完善个人信息' }]
})

function go(path) {
  router.push(path)
}

async function loadOverview() {
  try {
    const { data } = await api.get('/system/dashboard/overview/')
    stats.value = data
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '概览数据加载失败')
  }
}

onMounted(loadOverview)
</script>

<style scoped>
.hero {
  padding: 24px;
  margin-bottom: 18px;
}

.cards {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}

.stat {
  padding: 18px;
}

.stat h3 {
  margin: 0;
  color: #335f53;
  font-size: 14px;
}

.stat strong {
  display: block;
  margin-top: 10px;
  font-size: 34px;
  color: #0f3f31;
}

.actions {
  padding: 24px;
}

.quick-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 12px;
}

.quick-item {
  border: 1px solid rgba(26, 105, 81, 0.22);
  background: linear-gradient(140deg, rgba(255, 255, 255, 0.95), rgba(230, 244, 238, 0.9));
  border-radius: 14px;
  text-align: left;
  padding: 14px;
  cursor: pointer;
  transition: transform 0.22s ease, box-shadow 0.22s ease;
}

.quick-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 24px rgba(31, 109, 86, 0.16);
}

.quick-item strong {
  display: block;
  color: #174f3f;
  margin-bottom: 8px;
}

.quick-item span {
  color: #3f685c;
  font-size: 13px;
}

@media (max-width: 960px) {
  .cards {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .quick-grid {
    grid-template-columns: 1fr;
  }
}
</style>
