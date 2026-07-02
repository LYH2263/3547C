<template>
  <section class="reveal">
    <header class="panel page-head">
      <h1 class="page-title brand-font">学生中心</h1>
      <p class="page-subtitle">按学期完成选课退课、课表查询、成绩查看与分析。</p>
    </header>

    <div class="layout">
      <article class="panel block">
        <div class="block-head">
          <h3>选课大厅</h3>
          <div class="head-actions">
            <el-input v-model.trim="courseKeyword" placeholder="课程关键词" clearable @change="loadCourses" />
            <el-button text type="primary" @click="loadCourses">查询</el-button>
          </div>
        </div>
        <el-table :data="courses" size="small" height="240">
          <el-table-column prop="name" label="课程" min-width="150" />
          <el-table-column prop="code" label="代码" width="110" />
          <el-table-column prop="department_name" label="院系" min-width="120" />
          <el-table-column prop="credits" label="学分" width="70" />
          <el-table-column prop="semester" label="学期" min-width="120" />
          <el-table-column label="操作" width="90">
            <template #default="scope">
              <el-button size="small" type="primary" plain @click="enroll(scope.row)">选课</el-button>
            </template>
          </el-table-column>
        </el-table>
      </article>

      <article class="panel block">
        <div class="block-head">
          <h3>我的选课</h3>
          <el-button text type="primary" @click="exportCsv('/enrollments/export_csv/')">导出</el-button>
        </div>
        <el-table :data="enrollments" size="small" height="220">
          <el-table-column prop="course_name" label="课程" min-width="150" />
          <el-table-column prop="semester" label="学期" width="120" />
          <el-table-column prop="status" label="状态" width="90" />
          <el-table-column label="操作" width="90">
            <template #default="scope">
              <el-button size="small" type="warning" plain @click="withdraw(scope.row)">退选</el-button>
            </template>
          </el-table-column>
        </el-table>
      </article>

      <article class="panel block">
        <div class="block-head">
          <h3>课表查询</h3>
          <div class="head-actions">
            <el-input v-model.trim="semester" placeholder="学期" style="width: 160px" />
            <el-input v-model.trim="week" placeholder="周次" style="width: 100px" />
            <el-button text type="primary" @click="loadTimetable">查询</el-button>
          </div>
        </div>
        <el-table :data="timetable" size="small" height="220">
          <el-table-column prop="course_name" label="课程" min-width="130" />
          <el-table-column prop="teacher_name" label="教师" width="100" />
          <el-table-column prop="weekday" label="周" width="50" />
          <el-table-column prop="section" label="节次" width="90" />
          <el-table-column prop="classroom" label="地点" min-width="120" />
          <el-table-column prop="week_range" label="周次" min-width="100" />
        </el-table>
      </article>

      <article class="panel block">
        <div class="block-head">
          <h3>成绩查询</h3>
          <el-button text type="primary" @click="exportCsv('/grades/export_csv/')">导出</el-button>
        </div>
        <el-table :data="grades" size="small" height="190">
          <el-table-column prop="course_name" label="课程" min-width="140" />
          <el-table-column prop="regular_score" label="平时" width="70" />
          <el-table-column prop="final_score" label="期末" width="70" />
          <el-table-column prop="total_score" label="总评" width="70" />
          <el-table-column prop="audit_status" label="审核" width="90" />
        </el-table>
        <div class="analysis">
          <strong>平均分：{{ analysis.avg_score ?? 0 }}</strong>
          <span>通过率：{{ analysis.pass_rate ?? 0 }}%</span>
          <span>课程数：{{ analysis.course_count ?? 0 }}</span>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import api from '../utils/api'
import { downloadWithAuth } from '../utils/download'

const semester = ref('2026-2027-1')
const week = ref('')
const courseKeyword = ref('')

const courses = ref([])
const enrollments = ref([])
const timetable = ref([])
const grades = ref([])
const analysis = ref({})

function rows(payload) {
  return payload?.results || payload || []
}

async function loadCourses() {
  try {
    const { data } = await api.get('/courses/', {
      params: { status: 'enabled', semester: semester.value, keyword: courseKeyword.value, page_size: 100 },
    })
    courses.value = rows(data)
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '课程加载失败')
  }
}

async function loadEnrollments() {
  try {
    const { data } = await api.get('/enrollments/', { params: { page_size: 100 } })
    enrollments.value = rows(data)
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '选课记录加载失败')
  }
}

async function loadTimetable() {
  try {
    const { data } = await api.get('/enrollments/mine_timetable/', {
      params: { semester: semester.value, week: week.value },
    })
    timetable.value = rows(data)
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '课表加载失败')
  }
}

async function loadGrades() {
  try {
    const [gradeRes, analysisRes] = await Promise.all([
      api.get('/grades/', { params: { semester: semester.value, page_size: 100 } }),
      api.get('/grades/analysis/', { params: { semester: semester.value } }),
    ])
    grades.value = rows(gradeRes.data)
    analysis.value = analysisRes.data
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '成绩加载失败')
  }
}

async function enroll(course) {
  try {
    await api.post('/enrollments/', {
      course: course.id,
      semester: semester.value,
      status: 'selected',
    })
    ElMessage.success('选课成功')
    await loadEnrollments()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '选课失败')
  }
}

async function withdraw(enrollment) {
  try {
    await api.post(`/enrollments/${enrollment.id}/withdraw/`)
    ElMessage.success('退选成功')
    await loadEnrollments()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '退选失败')
  }
}

async function exportCsv(path, fallbackName = 'export.csv') {
  try {
    await downloadWithAuth(path, fallbackName)
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '导出失败，请重新登录后重试')
  }
}

onMounted(async () => {
  await Promise.all([loadCourses(), loadEnrollments(), loadTimetable(), loadGrades()])
})
</script>

<style scoped>
.page-head {
  padding: 22px;
  margin-bottom: 14px;
}

.layout {
  display: grid;
  gap: 14px;
}

.block {
  padding: 16px;
}

.block-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  gap: 10px;
}

.block h3 {
  margin: 0;
  color: #1f4f40;
}

.head-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.analysis {
  margin-top: 10px;
  display: flex;
  gap: 16px;
  color: #1f4e40;
}

@media (max-width: 820px) {
  .block-head {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
