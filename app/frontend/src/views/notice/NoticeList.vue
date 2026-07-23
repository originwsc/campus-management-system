<template>
  <div>
    <el-button type="primary" @click="showDialog()" v-if="role==='admin'">发布公告</el-button>
    <el-table :data="notices" style="margin-top:20px">
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="publisher_name" label="发布人" />
      <el-table-column prop="create_time" label="时间" />
      <el-table-column label="操作">
        <template #default="{row}">
          <el-button size="small" @click="viewDetail(row)">详情</el-button>
          <el-button v-if="role==='admin'" size="small" @click="showDialog(row)">编辑</el-button>
          <el-button v-if="role==='admin'" size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-dialog v-model="visible" :title="isEdit?'编辑公告':'发布公告'">
      <el-form :model="form">
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="内容"><el-input v-model="form.content" type="textarea" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="visible=false">取消</el-button>
        <el-button type="primary" @click="submit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { getNotices, addNotice, updateNotice, deleteNotice } from '@/api/user'

const role = computed(() => localStorage.getItem('role'))
const notices = ref([])
const visible = ref(false), isEdit = ref(false)
const form = reactive({ title:'', content:'', id:null })

async function fetchData() {
  const { data } = await getNotices()
  notices.value = data.records
}
function showDialog(row) {
  if (row) {
    isEdit.value = true
    Object.assign(form, row)
  } else {
    isEdit.value = false
    Object.assign(form, { title:'', content:'', id:null })
  }
  visible.value = true
}
async function submit() {
  if (isEdit.value) {
    await updateNotice(form.id, { title: form.title, content: form.content })
  } else {
    await addNotice({ title: form.title, content: form.content })
  }
  visible.value = false
  fetchData()
}
function viewDetail(row) {
  alert(row.content)
}
async function handleDelete(id) {
  await deleteNotice(id)
  fetchData()
}
onMounted(fetchData)
</script>
