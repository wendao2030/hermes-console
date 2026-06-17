<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Table, Tag, Drawer } from 'ant-design-vue'
import type { ErrorReport } from '../api/errors'
import { fetchErrors } from '../api/errors'

const errors = ref<ErrorReport[]>([])
const loading = ref(false)
const detail = ref<ErrorReport | null>(null)
const drawerOpen = computed({
  get: () => detail.value !== null,
  set: (v) => { if (!v) detail.value = null }
})

const columns = [
  { title: '时间', dataIndex: 'created_at', key: 'time', width: 180 },
  { title: '设备', dataIndex: 'device_id', key: 'device', width: 140, ellipsis: true },
  { title: '类型', dataIndex: 'error_type', key: 'type', width: 100 },
  { title: '错误信息', dataIndex: 'message', key: 'msg', ellipsis: true },
  { title: '版本', dataIndex: 'client_version', key: 'ver', width: 100 },
  { title: '系统', dataIndex: 'os_info', key: 'os', width: 140, ellipsis: true },
]

async function loadErrors() {
  loading.value = true
  try {
    errors.value = await fetchErrors(1, 100)
  } finally {
    loading.value = false
  }
}

function showDetail(record: ErrorReport) {
  detail.value = record
}

onMounted(loadErrors)
</script>

<template>
  <div>
    <h2 style="margin-bottom:20px">错误报告</h2>
    <Table :columns="columns" :dataSource="errors" :loading="loading" rowKey="id" @row-click="showDetail"
      :pagination="{ pageSize: 20 }" style="cursor:pointer" />

    <Drawer title="错误详情" v-model:open="drawerOpen" width="640px" placement="right">
      <template v-if="detail">
        <p><strong>时间:</strong> {{ detail.created_at }}</p>
        <p><strong>设备:</strong> {{ detail.device_id }}</p>
        <p><strong>类型:</strong> <Tag color="red">{{ detail.error_type }}</Tag></p>
        <p><strong>版本:</strong> {{ detail.client_version }}</p>
        <p><strong>系统:</strong> {{ detail.os_info }}</p>
        <p><strong>错误信息:</strong></p>
        <pre style="background:#f5f5f5;padding:12px;border-radius:6px;font-size:13px;max-height:200px;overflow:auto">{{ detail.message }}</pre>
        <p><strong>堆栈:</strong></p>
        <pre style="background:#f5f5f5;padding:12px;border-radius:6px;font-size:12px;max-height:300px;overflow:auto">{{ detail.stack_trace }}</pre>
      </template>
    </Drawer>
  </div>
</template>
