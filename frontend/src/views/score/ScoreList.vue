<template>
  <div>
    <el-button type="primary" @click="showDialog()">录入成绩</el-button>
    <el-table :data="scores" style="margin-top:20px">
      <el-table-column prop="student_name" label="学生" />
      <el-table-column prop="course_name" label="课程" />
      <el-table-column prop="score" label="成绩" />
      <el-table-column prop="exam_type" label="考试类型" />
      <el-table-column label="操作">
        <template #default="{row}">
          <el-button size="small" @click="showDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-dialog v-model="visible" :title="isEdit?'编辑成绩':'录入成绩'">
      <el-form :model="form">
        <el-form-item label="学生ID"><el-input-number v-model="form.student_id" /></el-form-item>
        <el-form-item label="课程ID"><el-input-number v-model="form.course_id" /></el-form-item>
        <el-form-item label="成绩"><el-input-number v-model="form.score" :precision="1" /></el-form-item>
        <el-form-item label="考试类型"><el-input v-model="form.exam_type" /></el-form-item>
        <el-form-item label="日期"><el-input v-model="form.exam_date" /></el-form-item>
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
import { getScores, addScore, updateScore, deleteScore } from '@/api/user'

const scores = ref([])
const visible = ref(false), isEdit = ref(false)
const form = reactive({ student_id:null, course_id:null, score:0, exam_type:'期中', exam_date:'' })

async function fetchData() {
  const { data } = await getScores()
  scores.value = data.records
}
function showDialog(row) {
  if (row) {
    isEdit.value = true
    Object.assign(form, row)
  } else {
    isEdit.value = false
    Object.assign(form, { student_id:null, course_id:null, score:0, exam_type:'期中', exam_date:'' })
  }
  visible.value = true
}
async function submit() {
  if (isEdit.value) {
    await updateScore(form.id, { score: form.score, exam_type: form.exam_type, exam_date: form.exam_date })
  } else {
    await addScore(form)
  }
  visible.value = false
  fetchData()
}
async function handleDelete(id) {
  await deleteScore(id)
  fetchData()
}
onMounted(fetchData)
</script>
