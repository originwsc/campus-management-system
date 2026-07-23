<template>
  <div>
    <el-button type="primary" @click="showDialog()">新增用户</el-button>
    <el-table :data="users" style="margin-top:20px">
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column prop="role" label="角色" />
      <el-table-column label="操作">
        <template #default="{row}">
          <el-button size="small" @click="showDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-pagination v-model:current-page="page" :page-size="size" :total="total" @current-change="fetchData" layout="prev,pager,next" />

    <el-dialog v-model="visible" :title="isEdit?'编辑用户':'新增用户'">
      <el-form :model="form">
        <el-form-item label="用户名" v-if="!isEdit">
          <el-input v-model="form.username" />
        </el-form-item>
        <el-form-item label="密码" v-if="!isEdit">
          <el-input v-model="form.password" type="password" />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="form.real_name" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role">
            <el-option label="管理员" value="admin" />
            <el-option label="教师" value="teacher" />
            <el-option label="学生" value="student" />
          </el-select>
        </el-form-item>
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
import { getUsers, addUser, updateUser, deleteUser } from '@/api/user'

const page = ref(1), size = ref(10), total = ref(0), users = ref([])
const visible = ref(false), isEdit = ref(false)
const form = reactive({ username:'', password:'', real_name:'', role:'student', id:null })

async function fetchData() {
  const { data } = await getUsers({ page: page.value, size: size.value })
  users.value = data.records
  total.value = data.total
}
function showDialog(row) {
  if (row) {
    isEdit.value = true
    Object.assign(form, row)
    form.id = row.id
  } else {
    isEdit.value = false
    Object.assign(form, { username:'', password:'', real_name:'', role:'student', id:null })
  }
  visible.value = true
}
async function submit() {
  if (isEdit.value) {
    await updateUser(form.id, { real_name: form.real_name, role: form.role })
  } else {
    await addUser({ username: form.username, password: form.password, real_name: form.real_name, role: form.role })
  }
  visible.value = false
  fetchData()
}
async function handleDelete(id) {
  await deleteUser(id)
  fetchData()
}
onMounted(fetchData)
</script>
