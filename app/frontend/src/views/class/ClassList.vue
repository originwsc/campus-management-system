<template>
  <div>
    <el-button type="primary" @click="showDialog()">新增班级</el-button>
    <el-table :data="classes" style="margin-top:20px">
      <el-table-column prop="class_name" label="班级名" />
      <el-table-column prop="grade" label="年级" />
      <el-table-column prop="department" label="系部" />
      <el-table-column prop="head_teacher_name" label="班主任" />
      <el-table-column label="操作">
        <template #default="{row}">
          <el-button size="small" @click="showDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-dialog v-model="visible" :title="isEdit?'编辑班级':'新增班级'">
      <el-form :model="form">
        <el-form-item label="班级名"><el-input v-model="form.class_name" /></el-form-item>
        <el-form-item label="年级"><el-input v-model="form.grade" /></el-form-item>
        <el-form-item label="系部"><el-input v-model="form.department" /></el-form-item>
        <el-form-item label="班主任ID"><el-input-number v-model="form.head_teacher_id" /></el-form-item>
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
import { getClasses, addClass, updateClass, deleteClass } from '@/api/user'

const page = ref(1), size = ref(10), total = ref(0), classes = ref([])
const visible = ref(false), isEdit = ref(false)
const form = reactive({ class_name:'', grade:'', department:'', head_teacher_id: null, id:null })

async function fetchData() {
  const { data } = await getClasses({ page: page.value, size: size.value })
  classes.value = data.records
  total.value = data.total
}
function showDialog(row) {
  if (row) {
    isEdit.value = true
    Object.assign(form, row)
  } else {
    isEdit.value = false
    Object.assign(form, { class_name:'', grade:'', department:'', head_teacher_id: null, id:null })
  }
  visible.value = true
}
async function submit() {
  if (isEdit.value) {
    await updateClass(form.id, { class_name: form.class_name, grade: form.grade, department: form.department, head_teacher_id: form.head_teacher_id })
  } else {
    await addClass(form)
  }
  visible.value = false
  fetchData()
}
async function handleDelete(id) {
  await deleteClass(id)
  fetchData()
}
onMounted(fetchData)
</script>
