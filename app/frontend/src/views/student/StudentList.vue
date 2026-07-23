<template>
  <div>
    <el-button type="primary" @click="showDialog()">新增学生</el-button>
    <el-upload :before-upload="handleImport" accept=".csv" style="display:inline-block; margin-left:10px">
      <el-button>批量导入</el-button>
    </el-upload>
    <el-button @click="handleExport">导出</el-button>
    <el-table :data="students" style="margin-top:20px">
      <el-table-column prop="student_no" label="学号" />
      <el-table-column prop="name" label="姓名" />
      <el-table-column prop="gender" label="性别" />
      <el-table-column prop="class_name" label="班级" />
      <el-table-column label="操作">
        <template #default="{row}">
          <el-button size="small" @click="showDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-dialog v-model="visible" :title="isEdit?'编辑学生':'新增学生'">
      <el-form :model="form">
        <el-form-item label="学号"><el-input v-model="form.student_no" :disabled="isEdit" /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="性别"><el-select v-model="form.gender"><el-option label="男" value="男" /><el-option label="女" value="女" /></el-select></el-form-item>
        <el-form-item label="班级ID"><el-input-number v-model="form.class_id" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.phone" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="visible=false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getStudents, addStudent, updateStudent, deleteStudent, importStudents, exportStudents } from '@/api/user'
import { ElMessage } from 'element-plus'

const page = ref(1), size = ref(10), total = ref(0), students = ref([])
const visible = ref(false), isEdit = ref(false)
const form = reactive({ student_no:'', name:'', gender:'男', class_id:1, phone:'' })

async function fetchData() {
  const { data } = await getStudents({ page: page.value, size: size.value })
  students.value = data.records
  total.value = data.total
}
function showDialog(row) {
  if (row) {
    isEdit.value = true
    Object.assign(form, row)
  } else {
    isEdit.value = false
    Object.assign(form, { student_no:'', name:'', gender:'男', class_id:1, phone:'' })
  }
  visible.value = true
}
async function submit() {
  if (isEdit.value) {
    await updateStudent(form.id, { name: form.name, gender: form.gender, class_id: form.class_id, phone: form.phone })
  } else {
    await addStudent(form)
  }
  visible.value = false
  fetchData()
}
async function handleDelete(id) {
  await deleteStudent(id)
  fetchData()
}
async function handleImport(file) {
  const formData = new FormData()
  formData.append('file', file)
  await importStudents(formData)
  ElMessage.success('导入成功')
  fetchData()
  return false
}
async function handleExport() {
  const res = await exportStudents()
  const url = window.URL.createObjectURL(new Blob([res.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', 'students.csv')
  document.body.appendChild(link)
  link.click()
}
onMounted(fetchData)
</script>
