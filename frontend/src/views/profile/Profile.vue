<template>
  <div>
    <el-card>
      <h3>个人信息</h3>
      <el-form :model="info" label-width="100px">
        <el-form-item label="用户名"><el-input v-model="info.username" disabled /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="info.real_name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="info.phone" /></el-form-item>
        <el-button type="primary" @click="updateInfo">保存修改</el-button>
      </el-form>
    </el-card>
    <el-card style="margin-top:20px">
      <h3>修改密码</h3>
      <el-form :model="pwdForm" label-width="100px">
        <el-form-item label="旧密码"><el-input v-model="pwdForm.old_password" type="password" /></el-form-item>
        <el-form-item label="新密码"><el-input v-model="pwdForm.new_password" type="password" /></el-form-item>
        <el-button type="primary" @click="changePwd">修改密码</el-button>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { getProfile, updateProfile, changePassword } from '@/api/user'

const info = reactive({ username:'', real_name:'', phone:'' })
const pwdForm = reactive({ old_password:'', new_password:'' })

onMounted(async () => {
  const { data } = await getProfile()
  Object.assign(info, data)
})

async function updateInfo() {
  await updateProfile({ real_name: info.real_name, phone: info.phone })
  alert('保存成功')
}
async function changePwd() {
  await changePassword(pwdForm)
  alert('密码修改成功')
  pwdForm.old_password = pwdForm.new_password = ''
}
</script>
