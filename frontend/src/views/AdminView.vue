<template>
  <section class="reveal">
    <header class="panel page-head">
      <h1 class="page-title brand-font">教务管理台</h1>
      <p class="page-subtitle">统一维护组织结构、课程排课、成绩审核与系统权限，支持批量导出与备份恢复。</p>
    </header>

    <el-tabs v-model="activeTab" class="admin-tabs">
      <el-tab-pane label="组织架构" name="org">
        <div class="two-col">
          <article class="panel block">
            <div class="block-head">
              <h3>院系管理</h3>
              <el-button size="small" @click="loadAll">刷新</el-button>
            </div>
            <el-form :model="departmentForm" class="inline-form" @submit.prevent>
              <el-input v-model.trim="departmentForm.name" placeholder="院系名称" />
              <el-input v-model.trim="departmentForm.introduction" placeholder="院系简介" />
              <el-button type="primary" @click="createDepartment">新增</el-button>
            </el-form>
            <el-table :data="departments" size="small" height="260">
              <el-table-column prop="name" label="院系" min-width="130" />
              <el-table-column prop="introduction" label="简介" min-width="200" show-overflow-tooltip />
            </el-table>
          </article>

          <article class="panel block">
            <div class="block-head">
              <h3>专业与班级</h3>
            </div>
            <el-form :model="majorForm" class="inline-form" @submit.prevent>
              <el-input v-model.trim="majorForm.name" placeholder="专业名称" />
              <el-input v-model.trim="majorForm.code" placeholder="专业代码" />
              <PrettySelect v-model="majorForm.department" placeholder="选择院系" clearable>
                <el-option v-for="item in departments" :key="item.id" :label="item.name" :value="item.id" />
              </PrettySelect>
              <el-button type="primary" @click="createMajor">新增专业</el-button>
            </el-form>

            <el-form :model="classForm" class="inline-form" @submit.prevent>
              <el-input v-model.trim="classForm.name" placeholder="班级名称" />
              <PrettySelect v-model="classForm.major" placeholder="选择专业" clearable>
                <el-option v-for="item in majors" :key="item.id" :label="item.name" :value="item.id" />
              </PrettySelect>
              <PrettySelect v-model="classForm.counselor" placeholder="选择辅导员" clearable>
                <el-option v-for="item in counselors" :key="item.id" :label="item.first_name" :value="item.id" />
              </PrettySelect>
              <el-input-number v-model="classForm.enrollment_year" :min="2010" :max="2035" />
              <el-button type="primary" @click="createClass">新增班级</el-button>
            </el-form>

            <el-table :data="classes" size="small" height="220">
              <el-table-column prop="name" label="班级" min-width="120" />
              <el-table-column prop="major_name" label="专业" min-width="120" />
              <el-table-column prop="counselor_name" label="辅导员" min-width="100" />
              <el-table-column prop="enrollment_year" label="入学年" width="90" />
            </el-table>
          </article>
        </div>
      </el-tab-pane>

      <el-tab-pane label="课程排课" name="teaching">
        <div class="two-col">
          <article class="panel block">
            <div class="block-head">
              <h3>课程维护</h3>
              <el-button text type="primary" @click="exportCsv('/courses/export_csv/')">导出课程</el-button>
            </div>
            <el-form :model="courseForm" class="inline-form" @submit.prevent>
              <el-input v-model.trim="courseForm.name" placeholder="课程名称" />
              <el-input v-model.trim="courseForm.code" placeholder="课程代码" />
              <PrettySelect v-model="courseForm.department" placeholder="选择院系" clearable>
                <el-option v-for="item in departments" :key="item.id" :label="item.name" :value="item.id" />
              </PrettySelect>
              <el-input-number v-model="courseForm.credits" :min="0.5" :max="10" :step="0.5" />
              <PrettySelect v-model="courseForm.course_type" placeholder="课程类型">
                <el-option label="必修" value="required" />
                <el-option label="选修" value="elective" />
              </PrettySelect>
              <el-input v-model.trim="courseForm.semester" placeholder="开课学期" />
              <el-button type="primary" @click="createCourse">新增课程</el-button>
            </el-form>
            <el-table :data="courses" size="small" height="240">
              <el-table-column prop="name" label="课程" min-width="140" />
              <el-table-column prop="code" label="代码" width="110" />
              <el-table-column prop="department_name" label="院系" min-width="100" />
              <el-table-column prop="credits" label="学分" width="70" />
              <el-table-column prop="semester" label="学期" min-width="110" />
            </el-table>
          </article>

          <article class="panel block">
            <div class="block-head">
              <h3>教师分配与排课</h3>
              <el-button text type="primary" @click="exportCsv('/schedules/export_csv/')">导出排课</el-button>
            </div>
            <el-form :model="assignmentForm" class="inline-form" @submit.prevent>
              <PrettySelect v-model="assignmentForm.teacher" placeholder="选择教师">
                <el-option v-for="item in teachers" :key="item.id" :label="item.first_name" :value="item.id" />
              </PrettySelect>
              <PrettySelect v-model="assignmentForm.course" placeholder="选择课程">
                <el-option v-for="item in courses" :key="item.id" :label="item.name" :value="item.id" />
              </PrettySelect>
              <el-button type="primary" @click="assignCourse">分配课程</el-button>
            </el-form>

            <el-form :model="scheduleForm" class="inline-form" @submit.prevent>
              <PrettySelect v-model="scheduleForm.course" placeholder="课程">
                <el-option v-for="item in courses" :key="item.id" :label="item.name" :value="item.id" />
              </PrettySelect>
              <PrettySelect v-model="scheduleForm.teacher" placeholder="教师">
                <el-option v-for="item in teachers" :key="item.id" :label="item.first_name" :value="item.id" />
              </PrettySelect>
              <PrettySelect v-model="scheduleForm.class_group" placeholder="班级">
                <el-option v-for="item in classes" :key="item.id" :label="item.name" :value="item.id" />
              </PrettySelect>
              <el-input-number v-model="scheduleForm.weekday" :min="1" :max="7" />
              <el-input v-model.trim="scheduleForm.section" placeholder="节次" />
              <el-input v-model.trim="scheduleForm.classroom" placeholder="上课地点" />
              <el-input v-model.trim="scheduleForm.week_range" placeholder="周次范围" />
              <el-input v-model.trim="scheduleForm.semester" placeholder="学期" />
              <el-button type="primary" @click="createSchedule">新增排课</el-button>
            </el-form>

            <el-table :data="schedules" size="small" height="200">
              <el-table-column prop="course_name" label="课程" min-width="130" />
              <el-table-column prop="teacher_name" label="教师" width="90" />
              <el-table-column prop="class_name" label="班级" width="100" />
              <el-table-column prop="weekday" label="周" width="50" />
              <el-table-column prop="section" label="节次" width="90" />
              <el-table-column prop="classroom" label="地点" min-width="100" />
            </el-table>
          </article>
        </div>
      </el-tab-pane>

      <el-tab-pane label="成绩与系统" name="system">
        <div class="two-col">
          <article class="panel block">
            <div class="block-head">
              <h3>成绩审核</h3>
              <el-button text type="primary" @click="exportCsv('/grades/export_csv/')">导出成绩</el-button>
            </div>
            <el-table :data="grades" size="small" height="320">
              <el-table-column prop="student_name" label="学生" width="90" />
              <el-table-column prop="course_name" label="课程" min-width="130" />
              <el-table-column prop="regular_score" label="平时" width="70" />
              <el-table-column prop="final_score" label="期末" width="70" />
              <el-table-column prop="total_score" label="总评" width="70" />
              <el-table-column prop="audit_status" label="状态" width="90" />
              <el-table-column label="操作" width="180" fixed="right">
                <template #default="scope">
                  <el-button
                    size="small"
                    type="success"
                    plain
                    :disabled="scope.row.audit_status === 'approved'"
                    @click="auditGrade(scope.row.id, 'approved')"
                  >通过</el-button>
                  <el-button
                    size="small"
                    type="warning"
                    plain
                    :disabled="scope.row.audit_status === 'rejected'"
                    @click="auditGrade(scope.row.id, 'rejected')"
                  >驳回</el-button>
                </template>
              </el-table-column>
            </el-table>
          </article>

          <article class="panel block">
            <div class="block-head">
              <h3>权限与日志</h3>
              <div class="head-actions">
                <PrettySelect v-model="permissionRoleFilter" placeholder="筛选角色" clearable>
                  <el-option label="超级管理员" value="super_admin" />
                  <el-option label="教务管理员" value="academic_admin" />
                  <el-option label="教师" value="teacher" />
                  <el-option label="学生" value="student" />
                  <el-option label="辅导员" value="counselor" />
                </PrettySelect>
                <el-button text type="primary" @click="downloadBackup">备份</el-button>
                <el-upload :show-file-list="false" :auto-upload="false" :on-change="restoreBackup">
                  <el-button text type="primary">恢复</el-button>
                </el-upload>
              </div>
            </div>

            <el-table :data="filteredPermissions" size="small" height="220">
              <el-table-column prop="role" label="角色" width="120">
                <template #default="scope">{{ roleLabel(scope.row.role) }}</template>
              </el-table-column>
              <el-table-column prop="module_name" label="模块" min-width="130">
                <template #default="scope">{{ moduleLabel(scope.row.module_name) }}</template>
              </el-table-column>
              <el-table-column prop="can_view" label="查看" width="68">
                <template #default="scope">
                  <el-switch
                    :model-value="scope.row.can_view"
                    size="small"
                    :loading="permissionSaving(scope.row.id, 'can_view')"
                    @change="(value) => updatePermission(scope.row, 'can_view', value)"
                  />
                </template>
              </el-table-column>
              <el-table-column prop="can_create" label="创建" width="68">
                <template #default="scope">
                  <el-switch
                    :model-value="scope.row.can_create"
                    size="small"
                    :loading="permissionSaving(scope.row.id, 'can_create')"
                    @change="(value) => updatePermission(scope.row, 'can_create', value)"
                  />
                </template>
              </el-table-column>
              <el-table-column prop="can_update" label="编辑" width="68">
                <template #default="scope">
                  <el-switch
                    :model-value="scope.row.can_update"
                    size="small"
                    :loading="permissionSaving(scope.row.id, 'can_update')"
                    @change="(value) => updatePermission(scope.row, 'can_update', value)"
                  />
                </template>
              </el-table-column>
              <el-table-column prop="can_delete" label="删除" width="68">
                <template #default="scope">
                  <el-switch
                    :model-value="scope.row.can_delete"
                    size="small"
                    :loading="permissionSaving(scope.row.id, 'can_delete')"
                    @change="(value) => updatePermission(scope.row, 'can_delete', value)"
                  />
                </template>
              </el-table-column>
              <el-table-column prop="can_export" label="导出" width="68">
                <template #default="scope">
                  <el-switch
                    :model-value="scope.row.can_export"
                    size="small"
                    :loading="permissionSaving(scope.row.id, 'can_export')"
                    @change="(value) => updatePermission(scope.row, 'can_export', value)"
                  />
                </template>
              </el-table-column>
            </el-table>

            <h4 class="log-title">登录日志</h4>
            <el-table :data="loginLogs" size="small" height="140">
              <el-table-column prop="username" label="用户名" width="120" />
              <el-table-column prop="is_success" label="结果" width="60">
                <template #default="scope">{{ scope.row.is_success ? '成功' : '失败' }}</template>
              </el-table-column>
              <el-table-column prop="ip_address" label="IP" min-width="120" />
              <el-table-column prop="created_at" label="时间" min-width="150" />
            </el-table>
          </article>
        </div>
      </el-tab-pane>
    </el-tabs>
  </section>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'

import PrettySelect from '../components/PrettySelect.vue'
import api from '../utils/api'
import { downloadWithAuth } from '../utils/download'

const activeTab = ref('org')

const departments = ref([])
const majors = ref([])
const classes = ref([])
const courses = ref([])
const schedules = ref([])
const grades = ref([])
const permissions = ref([])
const loginLogs = ref([])
const teachers = ref([])
const counselors = ref([])
const permissionRoleFilter = ref('')
const permissionSavingState = reactive({})

const departmentForm = reactive({ name: '', introduction: '' })
const majorForm = reactive({ name: '', code: '', department: null, schooling_years: 4 })
const classForm = reactive({ name: '', major: null, counselor: null, enrollment_year: 2024 })
const courseForm = reactive({
  name: '',
  code: '',
  department: null,
  credits: 2,
  periods: 32,
  course_type: 'required',
  semester: '2026-2027-1',
  status: 'enabled',
})
const assignmentForm = reactive({ teacher: null, course: null })
const scheduleForm = reactive({
  course: null,
  teacher: null,
  class_group: null,
  semester: '2026-2027-1',
  weekday: 1,
  section: '1-2节',
  classroom: '',
  week_range: '1-16周',
})

const roleLabelMap = {
  super_admin: '超级管理员',
  academic_admin: '教务管理员',
  teacher: '教师',
  student: '学生',
  counselor: '辅导员',
}

const moduleLabelMap = {
  department: '院系',
  major: '专业',
  class_group: '班级',
  user: '用户',
  course: '课程',
  teacher_course: '教师授课',
  schedule: '排课',
  enrollment: '选课',
  grade: '成绩',
  attendance: '考勤',
  role_permission: '角色权限',
  system: '系统配置',
}

const filteredPermissions = computed(() => {
  if (!permissionRoleFilter.value) return permissions.value
  return permissions.value.filter((item) => item.role === permissionRoleFilter.value)
})

function roleLabel(role) {
  return roleLabelMap[role] || role
}

function moduleLabel(moduleName) {
  return moduleLabelMap[moduleName] || moduleName
}

function permissionSaving(id, field) {
  return Boolean(permissionSavingState[`${id}:${field}`])
}

async function updatePermission(row, field, value) {
  if (!row?.id || permissionSaving(row.id, field)) return
  const previous = !value
  const key = `${row.id}:${field}`
  permissionSavingState[key] = true
  row[field] = value
  try {
    await api.patch(`/system/permissions/${row.id}/`, { [field]: value })
    ElMessage.success('权限已更新')
  } catch (error) {
    row[field] = previous
    ElMessage.error(error?.response?.data?.detail || '权限更新失败')
  } finally {
    permissionSavingState[key] = false
  }
}

function rows(payload) {
  return payload?.results || payload || []
}

function resetForm(form) {
  Object.keys(form).forEach((key) => {
    if (typeof form[key] === 'number') return
    if (typeof form[key] === 'string') {
      form[key] = ''
      return
    }
    form[key] = null
  })
}

async function loadAll() {
  try {
    const [
      departmentRes,
      majorRes,
      classRes,
      courseRes,
      scheduleRes,
      gradeRes,
      permissionRes,
      loginLogRes,
      teacherRes,
      counselorRes,
    ] = await Promise.all([
      api.get('/departments/?page_size=100'),
      api.get('/majors/?page_size=100'),
      api.get('/classes/?page_size=100'),
      api.get('/courses/?page_size=100'),
      api.get('/schedules/?page_size=100'),
      api.get('/grades/?page_size=100'),
      api.get('/system/permissions/?page_size=100'),
      api.get('/users/login-logs/?page_size=20'),
      api.get('/users/accounts/?role=teacher&page_size=100'),
      api.get('/users/accounts/?role=counselor&page_size=100'),
    ])

    departments.value = rows(departmentRes.data)
    majors.value = rows(majorRes.data)
    classes.value = rows(classRes.data)
    courses.value = rows(courseRes.data)
    schedules.value = rows(scheduleRes.data)
    grades.value = rows(gradeRes.data)
    permissions.value = rows(permissionRes.data)
    loginLogs.value = rows(loginLogRes.data)
    teachers.value = rows(teacherRes.data)
    counselors.value = rows(counselorRes.data)
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '管理数据加载失败')
  }
}

async function createDepartment() {
  if (!departmentForm.name) {
    ElMessage.warning('请填写院系名称')
    return
  }
  try {
    await api.post('/departments/', departmentForm)
    ElMessage.success('院系已创建')
    resetForm(departmentForm)
    await loadAll()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '创建失败')
  }
}

async function createMajor() {
  try {
    await api.post('/majors/', majorForm)
    ElMessage.success('专业已创建')
    majorForm.name = ''
    majorForm.code = ''
    majorForm.department = null
    await loadAll()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '创建失败')
  }
}

async function createClass() {
  try {
    await api.post('/classes/', classForm)
    ElMessage.success('班级已创建')
    classForm.name = ''
    classForm.major = null
    classForm.counselor = null
    await loadAll()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '创建失败')
  }
}

async function createCourse() {
  try {
    await api.post('/courses/', courseForm)
    ElMessage.success('课程已创建')
    courseForm.name = ''
    courseForm.code = ''
    await loadAll()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '创建失败')
  }
}

async function assignCourse() {
  try {
    await api.post('/teacher-courses/', assignmentForm)
    ElMessage.success('课程分配成功')
    assignmentForm.teacher = null
    assignmentForm.course = null
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '分配失败')
  }
}

async function createSchedule() {
  try {
    await api.post('/schedules/', scheduleForm)
    ElMessage.success('排课创建成功')
    await loadAll()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '排课失败，可能存在冲突')
  }
}

async function auditGrade(id, auditStatus) {
  try {
    await api.post(`/grades/${id}/audit/`, {
      audit_status: auditStatus,
      audit_note: auditStatus === 'approved' ? '审核通过' : '审核驳回',
    })
    ElMessage.success('审核完成')
    await loadAll()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '审核失败')
  }
}

async function exportCsv(path, fallbackName = 'export.csv') {
  try {
    await downloadWithAuth(path, fallbackName)
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '导出失败，请重新登录后重试')
  }
}

async function downloadBackup() {
  try {
    await downloadWithAuth('/system/backup/', 'jiaowu_backup.json')
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '备份下载失败，请重新登录后重试')
  }
}

async function restoreBackup(file) {
  const formData = new FormData()
  formData.append('file', file.raw)
  try {
    await api.post('/system/restore/', formData)
    ElMessage.success('恢复完成')
    await loadAll()
  } catch (error) {
    ElMessage.error(error?.response?.data?.detail || '恢复失败')
  }
}

onMounted(loadAll)
</script>

<style scoped>
.page-head {
  padding: 22px;
  margin-bottom: 16px;
}

.admin-tabs :deep(.el-tabs__header) {
  margin-bottom: 14px;
}

.two-col {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

.block {
  padding: 16px;
}

.block-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
}

.head-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.block h3 {
  margin: 0;
  font-size: 18px;
  color: #1d4f40;
}

.inline-form {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin-bottom: 10px;
}

.log-title {
  margin: 10px 0 6px;
  color: #2d5d4f;
}

@media (max-width: 1080px) {
  .two-col {
    grid-template-columns: 1fr;
  }

  .inline-form {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .head-actions {
    flex-wrap: wrap;
    justify-content: flex-end;
  }
}

@media (max-width: 680px) {
  .inline-form {
    grid-template-columns: 1fr;
  }
}
</style>
