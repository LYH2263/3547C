<template>
  <section class="reveal">
    <header class="panel page-head">
      <h1 class="page-title brand-font">辅导员中心</h1>
      <p class="page-subtitle">查看所带班级、学生名单、课表与成绩分布，支持导出数据。</p>
    </header>

    <div class="layout">
      <article class="panel block">
        <div class="block-head">
          <h3>所带班级</h3>
          <el-button text type="primary" @click="loadData">刷新</el-button>
        </div>
        <el-table :data="classes" size="small" height="190">
          <el-table-column prop="name" label="班级" min-width="120" />
          <el-table-column prop="major_name" label="专业" min-width="120" />
          <el-table-column prop="department_name" label="院系" min-width="120" />
          <el-table-column prop="enrollment_year" label="入学年" width="90" />
        </el-table>
      </article>

      <article class="panel block">
        <div class="block-head">
          <h3>学生名单</h3>
          <el-button text type="primary" @click="exportCsv('/users/accounts/export_csv/')">导出</el-button>
        </div>
        <el-table :data="students" size="small" height="220">
          <el-table-column prop="first_name" label="姓名" width="100" />
          <el-table-column prop="employee_or_student_id" label="学号" min-width="120" />
          <el-table-column prop="major_name" label="专业" min-width="120" />
          <el-table-column prop="class_group_name" label="班级" min-width="120" />
          <el-table-column prop="phone" label="联系电话" min-width="120" />
        </el-table>
      </article>

      <article class="panel block">
        <div class="block-head">
          <h3>班级课表</h3>
          <div class="head-actions">
            <el-input v-model.trim="semester" placeholder="学期" style="width: 160px" />
            <el-input v-model.trim="week" placeholder="周次" style="width: 100px" />
            <el-button text type="primary" @click="loadTimetable">查询</el-button>
          </div>
        </div>
        <el-table :data="timetable" size="small" height="210">
          <el-table-column prop="course_name" label="课程" min-width="140" />
          <el-table-column prop="teacher_name" label="教师" width="100" />
          <el-table-column prop="class_name" label="班级" width="100" />
          <el-table-column prop="weekday" label="周" width="50" />
          <el-table-column prop="section" label="节次" width="90" />
          <el-table-column prop="classroom" label="地点" min-width="110" />
        </el-table>
      </article>

      <article class="panel block">
        <div class="block-head">
          <h3>成绩看板</h3>
          <el-button text type="primary" @click="exportCsv('/grades/export_csv/')">导出</el-button>
        </div>
        <el-table :data="grades" size="small" height="200">
          <el-table-column prop="student_name" label="学生" width="100" />
          <el-table-column prop="course_name" label="课程" min-width="140" />
          <el-table-column prop="total_score" label="总评" width="70" />
          <el-table-column prop="audit_status" label="审核" width="90" />
        </el-table>
      </article>
    </div>
  </section>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'

import api from '../utils/api'
import { downloadWithAuth } from '../utils/download'

const classes = ref([])
const students = ref([])
const timetable = ref([])
const grades = ref([])

const semester = ref('2026-2027-1')
const week = ref('')

function rows(payload) {
  return payload?.results || payload || []
}

async function loadData() {
  try {
    const [classRes, studentRes, gradeRes] = await Promise.all([
      api.get('/classes/?page_size=100'),
      api.get('/users/accounts/?role=student&page_size=100'),
      api.get('/grades/?page_size=100'),
    ])
    classes.value = rows(classRes.data)
    students.value = rows(studentRes.data)
    grades.value = rows(gradeRes.data)
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '辅导员数据加载失败')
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

async function exportCsv(path, fallbackName = 'export.csv') {
  try {
    await downloadWithAuth(path, fallbackName)
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '导出失败，请重新登录后重试')
  }
}

onMounted(async () => {
  await Promise.all([loadData(), loadTimetable()])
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
  gap: 8px;
  margin-bottom: 10px;
}

.block h3 {
  margin: 0;
  color: #1d4e3f;
}

.head-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

@media (max-width: 780px) {
  .block-head {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
