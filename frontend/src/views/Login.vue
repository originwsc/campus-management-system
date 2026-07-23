<template>
  <el-form @submit.prevent="handleLogin" class="login-form">
    <h2>校园学生管理系统</h2>
    <el-form-item>
      <el-input v-model="form.username" placeholder="用户名" />
    </el-form-item>
    <el-form-item>
      <el-input v-model="form.password" type="password" placeholder="密码" />
    </el-form-item>
    <el-button type="primary" native-type="submit" :loading="loading">登录</el-button>
  </el-form>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { login } from '@/api/user'
import { useRouter } from 'vue-router'

const router = useRouter()
const loading = ref(false)
const form = reactive({ username: '', password: '' })

async function handleLogin() {
  loading.value = true
  try {
    const { data } = await login(form)
    localStorage.setItem('token', data.token)
    localStorage.setItem('role', data.role)
    router.push('/dashboard')
  } catch (e) {
    // handled by interceptor
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-form {
  width: 300px;
  margin: 100px auto;
}
</style>
