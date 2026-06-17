<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Input, Button, Card, Typography, message } from 'ant-design-vue'
import { UserOutlined, LockOutlined } from '@ant-design/icons-vue'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const loading = ref(false)
const username = ref('admin')
const password = ref('')

async function handleLogin() {
  if (!username.value || !password.value) {
    message.warning('请输入用户名和密码')
    return
  }
  loading.value = true
  try {
    const ok = await auth.login(username.value, password.value)
    if (ok) {
      message.success('登录成功')
      router.push('/')
    } else {
      message.error('用户名或密码错误')
    }
  } catch (e: any) {
    message.error('登录失败: ' + (e.message || '网络错误'))
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-bg">
    <Card class="login-card" :bordered="false">
      <div class="login-logo">
        <div class="logo-icon">H</div>
        <Typography.Title :level="3" style="margin:12px 0 0">Hermes Console</Typography.Title>
        <Typography.Text type="secondary">后台管理系统</Typography.Text>
      </div>
      <div style="margin-top:32px">
        <div style="margin-bottom:16px">
          <Input v-model:value="username" size="large" placeholder="用户名">
            <template #prefix><UserOutlined /></template>
          </Input>
        </div>
        <div style="margin-bottom:24px">
          <Input.Password v-model:value="password" size="large" placeholder="密码" @keyup.enter="handleLogin">
            <template #prefix><LockOutlined /></template>
          </Input.Password>
        </div>
        <Button type="primary" size="large" block :loading="loading" @click="handleLogin">登 录</Button>
      </div>
    </Card>
  </div>
</template>

<style scoped>
.login-bg {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}
.login-card {
  width: 400px;
  border-radius: 12px;
  box-shadow: 0 20px 60px rgba(0,0,0,.15);
}
.login-logo {
  text-align: center;
}
.logo-icon {
  width: 56px;
  height: 56px;
  margin: 0 auto;
  border-radius: 14px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: #fff;
  font-size: 28px;
  font-weight: 700;
  line-height: 56px;
}
</style>
