<template>
  <div class="login-bg">
    <section class="login-hero">
      <h1>云医约</h1>
      <p>云原生医院门诊预约挂号系统<br />统一号源、并发控制、预约状态闭环、运营可视化。</p>
      <p style="font-size:14px;color:#0f766e">患者预约 · 医师接诊 · 管理员运营，三端共用同一套后端服务。</p>
    </section>
    <section class="login-panel">
      <el-card class="login-card" shadow="never">
        <h2 style="margin:0 0 22px;text-align:center;color:#0f172a">登录系统</h2>
        <el-form :model="form" @keyup.enter="login">
          <el-form-item>
            <el-input v-model="form.username" size="large" placeholder="用户名" :prefix-icon="User" />
          </el-form-item>
          <el-form-item>
            <el-input v-model="form.password" size="large" type="password" show-password placeholder="密码" :prefix-icon="Lock" />
          </el-form-item>
          <el-button type="primary" size="large" style="width:100%" :loading="loading" @click="login">登录</el-button>
          <el-button size="large" style="width:100%;margin-top:10px" @click="registerDialog = true">注册患者账号</el-button>
        </el-form>
        <div class="demo-accounts">
          <el-button v-for="a in accounts" :key="a.u" size="small" @click="fill(a.u)">{{ a.label }}</el-button>
        </div>
      </el-card>
    </section>

    <el-dialog v-model="registerDialog" title="患者注册" width="420px">
      <el-form label-width="92px">
        <el-form-item label="用户名"><el-input v-model="reg.username" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="reg.password" type="password" /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="reg.realName" /></el-form-item>
        <el-form-item label="手机号"><el-input v-model="reg.phone" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="registerDialog=false">取消</el-button>
        <el-button type="primary" @click="register">注册并登录</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import http from '../api'

const router = useRouter()
const loading = ref(false)
const registerDialog = ref(false)
const form = reactive({ username: 'patient', password: '123456' })
const reg = reactive({ username: '', password: '123456', realName: '', phone: '' })
const accounts = [
  { label: '患者演示', u: 'patient' },
  { label: '医师演示', u: 'doctor' },
  { label: '管理员', u: 'admin' }
]

function fill(u) {
  form.username = u
  form.password = '123456'
}

async function login() {
  loading.value = true
  try {
    const data = await http.post('/auth/login', form)
    localStorage.setItem('yyy_user', JSON.stringify(data))
    ElMessage.success('登录成功')
    router.push({ 1: '/patient', 2: '/doctor', 3: '/admin' }[data.role])
  } finally {
    loading.value = false
  }
}

async function register() {
  await http.post('/auth/register', reg)
  ElMessage.success('注册成功，请登录')
  registerDialog.value = false
  form.username = reg.username
}
</script>
