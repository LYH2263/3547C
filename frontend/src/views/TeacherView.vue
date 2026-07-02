<template>
  <section class="reveal">
    <header class="panel page-head">
      <h1 class="page-title brand-font">授课中心</h1>
      <p class="page-subtitle">查看授课安排，完成成绩录入、考勤登记与课程资料上传。</p>
    </header>

    <div class="layout">
      <article class="panel block">
        <div class="block-head">
          <h3>我的排课</h3>
          <el-button text type="primary" @click="loadData">刷新</el-button>
        </div>
        <el-table :data="schedules" size="small" height="240">
          <el-table-column prop="course_name" label="课程" min-width="140" />
          <el-table-column prop="class_name" label="班级" width="100" />
          <el-table-column prop="semester" label="学期" width="120" />
          <el-table-column prop="weekday" label="周" width="50" />
          <el-table-column prop="section" label="节次" width="90" />
          <el-table-column prop="classroom" label="地点" min-width="100" />
        </el-table>
      </article>

      <article class="panel block">
        <div class="block-head">
          <h3>成绩录入</h3>
        </div>
        <el-form :model="gradeForm" class="grid-form" @submit.prevent>
          <PrettySelect v-model="gradeForm.enrollment" placeholder="选课记录">
            <el-option
              v-for="item in enrollments"
              :key="item.id"
              :label="`${item.student_name}-${item.course_name}`"
              :value="item.id"
            />
          </PrettySelect>
          <PrettySelect v-model="gradeForm.student" placeholder="学生">
            <el-option v-for="item in students" :key="item.id" :label="item.first_name" :value="item.id" />
          </PrettySelect>
          <PrettySelect v-model="gradeForm.course" placeholder="课程">
            <el-option v-for="item in teacherCourses" :key="item.id" :label="item.name" :value="item.id" />
          </PrettySelect>
          <el-input v-model.trim="gradeForm.semester" placeholder="学期" />
          <el-input-number v-model="gradeForm.regular_score" :min="0" :max="100" />
          <el-input-number v-model="gradeForm.final_score" :min="0" :max="100" />
          <el-button type="primary" @click="createGrade">提交成绩</el-button>
        </el-form>

        <el-table :data="grades" size="small" height="180">
          <el-table-column prop="student_name" label="学生" width="90" />
          <el-table-column prop="course_name" label="课程" min-width="120" />
          <el-table-column prop="total_score" label="总评" width="70" />
          <el-table-column prop="audit_status" label="审核" width="90" />
        </el-table>
      </article>

      <article class="panel block">
        <div class="block-head">
          <h3>考勤登记</h3>
        </div>
        <el-form :model="attendanceForm" class="grid-form" @submit.prevent>
          <PrettySelect v-model="attendanceForm.schedule" placeholder="排课">
            <el-option v-for="item in schedules" :key="item.id" :label="`${item.course_name}-${item.class_name}`" :value="item.id" />
          </PrettySelect>
          <PrettySelect v-model="attendanceForm.student" placeholder="学生">
            <el-option v-for="item in students" :key="item.id" :label="item.first_name" :value="item.id" />
          </PrettySelect>
          <PrettySelect v-model="attendanceForm.status" placeholder="状态">
            <el-option label="出勤" value="present" />
            <el-option label="迟到" value="late" />
            <el-option label="缺勤" value="absent" />
            <el-option label="请假" value="leave" />
          </PrettySelect>
          <el-date-picker v-model="attendanceForm.attendance_date" type="date" value-format="YYYY-MM-DD" placeholder="日期" />
          <el-input v-model.trim="attendanceForm.remark" placeholder="备注" />
          <el-button type="primary" @click="createAttendance">提交考勤</el-button>
        </el-form>
      </article>

      <article class="panel block">
        <div class="block-head">
          <h3>课程资料</h3>
        </div>
        <el-form :model="materialForm" class="grid-form" @submit.prevent>
          <PrettySelect v-model="materialForm.schedule" placeholder="排课">
            <el-option v-for="item in schedules" :key="item.id" :label="`${item.course_name}-${item.class_name}`" :value="item.id" />
          </PrettySelect>
          <el-input v-model.trim="materialForm.title" placeholder="资料标题" />
          <el-input v-model.trim="materialForm.file_url" placeholder="资料链接" />
          <el-input v-model.trim="materialForm.description" placeholder="资料说明" />
          <el-button type="primary" @click="createMaterial">上传资料</el-button>
        </el-form>

        <el-table :data="materials" size="small" height="170">
          <el-table-column prop="title" label="标题" min-width="140" />
          <el-table-column prop="course_name" label="课程" min-width="120" />
          <el-table-column label="链接" width="90">
            <template #default="scope">
              <a :href="scope.row.file_url" target="_blank" rel="noreferrer">打开</a>
            </template>
          </el-table-column>
        </el-table>
      </article>
    </div>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import PrettySelect from '../components/PrettySelect.vue'
import api from '../utils/api'

const schedules = ref([])
const grades = ref([])
const enrollments = ref([])
const students = ref([])
const teacherCourses = ref([])
const materials = ref([])

const gradeForm = reactive({
  enrollment: null,
  student: null,
  course: null,
  semester: '2026-2027-1',
  regular_score: 80,
  final_score: 80,
})

const attendanceForm = reactive({
  schedule: null,
  student: null,
  attendance_date: '',
  status: 'present',
  remark: '',
})

const materialForm = reactive({
  schedule: null,
  title: '',
  file_url: '',
  description: '',
})

function rows(payload) {
  return payload?.results || payload || []
}

async function loadData() {
  try {
    const [scheduleRes, gradeRes, enrollmentRes, studentRes, materialRes] = await Promise.all([
      api.get('/schedules/?page_size=100'),
      api.get('/grades/?page_size=100'),
      api.get('/enrollments/?page_size=100&status=selected'),
      api.get('/users/accounts/?role=student&page_size=100'),
      api.get('/materials/?page_size=100'),
    ])

    schedules.value = rows(scheduleRes.data)
    grades.value = rows(gradeRes.data)
    enrollments.value = rows(enrollmentRes.data)
    students.value = rows(studentRes.data)
    materials.value = rows(materialRes.data)

    const idSet = new Set(schedules.value.map((item) => item.course))
    teacherCourses.value = idSet.size
      ? (await api.get('/courses/?page_size=100')).data.results.filter((course) => idSet.has(course.id))
      : []
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '教师数据加载失败')
  }
}

async function createGrade() {
  try {
    await api.post('/grades/', gradeForm)
    ElMessage.success('成绩录入成功')
    await loadData()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '成绩录入失败')
  }
}

async function createAttendance() {
  try {
    await api.post('/attendance/', attendanceForm)
    ElMessage.success('考勤提交成功')
    attendanceForm.remark = ''
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '考勤提交失败')
  }
}

async function createMaterial() {
  try {
    await api.post('/materials/', materialForm)
    ElMessage.success('资料上传成功')
    materialForm.title = ''
    materialForm.file_url = ''
    materialForm.description = ''
    await loadData()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '资料上传失败')
  }
}

onMounted(loadData)
</script>

<style scoped>
.page-head {
  padding: 22px;
  margin-bottom: 14px;
}

.layout {
  display: grid;
  grid-template-columns: 1fr;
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
}

.block h3 {
  margin: 0;
  color: #1d4d3f;
}

.grid-form {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin-bottom: 12px;
}

@media (max-width: 860px) {
  .grid-form {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 620px) {
  .grid-form {
    grid-template-columns: 1fr;
  }
}
</style>
