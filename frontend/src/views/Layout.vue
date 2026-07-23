<template>
  <el-container style="height:100vh">
    <el-aside width="200px" style="background:#f5f7fa">
      <el-menu router :default-active="$route.path" class="el-menu-vertical-demo">
        <el-menu-item index="/dashboard">首页</el-menu-item>
        <el-menu-item index="/student" v-if="hasRole('admin','teacher')">学生管理</el-menu-item>
        <el-menu-item index="/class" v-if="hasRole('admin','teacher')">班级管理</el-menu-item>
        <el-menu-item index="/score" v-if="hasRole('admin','teacher')">成绩管理</el-menu-item>
        <el-menu-item index="/user" v-if="hasRole('admin')">用户管理</el-menu-item>
        <el-menu-item index="/notice">公告管理</el-menu-item>
        <el-menu-item index="/profile">个人中心</el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header style="text-align:right; font-size:14px">
        <span>{{ username }} ({{ role }})</span>
        <el-button style="margin-left:10px" @click="logout">退出</el-button>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const username = computed(() => localStorage.getItem('username') || '用户')
const role = computed(() => localStorage.getItem('role') || '')

function hasRole(...roles) {
  return roles.includes(role.value)
}
function logout() {
  localStorage.clear()
  router.push('/login')
}
</script>
