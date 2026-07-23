<template>
  <div>
    <h3>系统仪表盘</h3>
    <el-row :gutter="20">
      <el-col :span="6"><el-card><div>学生总数: {{ stats.student_count }}</div></el-card></el-col>
      <el-col :span="6"><el-card><div>班级总数: {{ stats.class_count }}</div></el-card></el-col>
      <el-col :span="6"><el-card><div>公告总数: {{ stats.notice_count }}</div></el-card></el-col>
      <el-col :span="6"><el-card><div>平均分: {{ stats.avg_score }}</div></el-card></el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getDashboardStats } from '@/api/user'

const stats = ref({})
onMounted(async () => {
  try {
    const { data } = await getDashboardStats()
    stats.value = data
  } catch (e) {}
})
</script>
