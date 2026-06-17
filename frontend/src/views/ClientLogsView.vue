<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Table, Tag, Input, Select } from 'ant-design-vue'
import { SearchOutlined } from '@ant-design/icons-vue'
import type { ClientLog } from '../api/logs'
import { fetchLogs } from '../api/logs'

const logs = ref<ClientLog[]>([])
const loading = ref(false)
const searchDevice = ref('')
const searchLevel = ref('')

const columns = [
  { title: '时间', dataIndex: 'created_at', key: 'time', width: 180 },
  { title: '设备', dataIndex: 'device_id', key: 'device', width: 160, ellipsis: true },
  { title: '级别', dataIndex: 'log_level', key: 'level', width: 80 },
  { title: '消息', dataIndex: 'message', key: 'msg', ellipsis: true },
]

async function loadLogs() {
  loading.value = true
  try {
    logs.value = await fetchLogs({
      page: 1,
      page_size: 100,
      device_id: searchDevice.value,
      level: searchLevel.value,
    })
  } finally {
    loading.value = false
  }
}

function getLevelColor(level: string) {
  if (level === 'ERROR') return 'red'
  if (level === 'WARN') return 'orange'
  return 'blue'
}

onMounted(loadLogs)
</script>

<template>
  <div>
    <h2 style="margin-bottom:20px">客户端日志</h2>
    <div style="display:flex;gap:12px;margin-bottom:16px">
      <Input v-model:value="searchDevice" placeholder="设备ID" style="width:200px" allowClear @pressEnter="loadLogs">
        <template #prefix><SearchOutlined /></template>
      </Input>
      <Select v-model:value="searchLevel" placeholder="日志级别" style="width:140px" allowClear @change="loadLogs">
        <Select.Option value="INFO">INFO</Select.Option>
        <Select.Option value="WARN">WARN</Select.Option>
        <Select.Option value="ERROR">ERROR</Select.Option>
      </Select>
    </div>

    <Table :columns="columns" :dataSource="logs" :loading="loading" rowKey="id"
      :pagination="{ pageSize: 50 }">
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'level'">
          <Tag :color="getLevelColor(record.log_level)">{{ record.log_level }}</Tag>
        </template>
      </template>
    </Table>
  </div>
</template>
