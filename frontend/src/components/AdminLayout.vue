<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Layout, Menu, Button, Dropdown } from 'ant-design-vue'
import { LogoutOutlined, MenuFoldOutlined, MenuUnfoldOutlined, UserOutlined } from '@ant-design/icons-vue'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const collapsed = ref(false)

const selectedKeys = ref<string[]>([route.path || '/'])
const menuItems = [
  { key: '/', label: '仪表盘' },
  { key: '/skills', label: '技能管理' },
  { key: '/errors', label: '错误报告' },
  { key: '/logs', label: '客户端日志' },
  { key: '/prompts', label: '🧠 Prompt 日志' },
]

function onMenuClick({ key }: { key: string }) {
  router.push(key)
}

onMounted(async () => {
  await auth.fetchUser()
  selectedKeys.value = [route.path]
})
</script>

<template>
  <Layout style="min-height:100vh">
    <Layout.Sider v-model:collapsed="collapsed" collapsible theme="dark" :trigger="null">
      <div class="sider-logo">
        <span v-if="!collapsed" class="logo-text">Hermes Console</span>
        <span v-else class="logo-text-short">H</span>
      </div>
      <Menu theme="dark" mode="inline" :selectedKeys="selectedKeys" :items="menuItems" @click="onMenuClick" />
    </Layout.Sider>
    <Layout>
      <Layout.Header class="header">
        <Button type="text" @click="collapsed = !collapsed" style="font-size:16px">
          <MenuUnfoldOutlined v-if="collapsed" />
          <MenuFoldOutlined v-else />
        </Button>
        <div style="flex:1" />
        <Dropdown>
          <Button type="text">
            <UserOutlined /> {{ auth.user?.username || 'Admin' }}
          </Button>
          <template #overlay>
            <Menu>
              <Menu.Item key="logout" @click="auth.logout(); router.push('/login')">
                <LogoutOutlined /> 退出登录
              </Menu.Item>
            </Menu>
          </template>
        </Dropdown>
      </Layout.Header>
      <Layout.Content class="content">
        <router-view />
      </Layout.Content>
    </Layout>
  </Layout>
</template>

<style scoped>
.sider-logo {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 700;
  font-size: 16px;
  border-bottom: 1px solid rgba(255,255,255,.1);
}
.logo-text-short {
  font-size: 22px;
}
.header {
  background: #fff;
  padding: 0 24px;
  display: flex;
  align-items: center;
  box-shadow: 0 1px 4px rgba(0,0,0,.06);
}
.content {
  margin: 24px;
  padding: 24px;
  background: #fff;
  border-radius: 8px;
  min-height: 280px;
}
</style>
