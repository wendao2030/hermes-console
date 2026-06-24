<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Table, Button, Modal, Tag, Input, Space, message } from 'ant-design-vue'
import { ArrowLeftOutlined } from '@ant-design/icons-vue'
import { fetchDevices, fetchPrompts, fetchPromptDetail } from '../api/prompts'
import type { DeviceSummary, PromptItem } from '../api/prompts'

// ── Level 1: Device list ────────────────────────────────────────────
const devices = ref<DeviceSummary[]>([])
const devicesLoading = ref(false)

async function loadDevices() {
  devicesLoading.value = true
  try {
    devices.value = await fetchDevices()
  } catch {
    message.error('加载设备列表失败')
  } finally {
    devicesLoading.value = false
  }
}

// ── Level 2: Prompts for selected device ─────────────────────────────
const selectedDevice = ref('')
const items = ref<PromptItem[]>([])
const itemsLoading = ref(false)
const total = ref(0)
const page = ref(1)
const pageSize = 20
const searchText = ref('')

function backToDevices() {
  selectedDevice.value = ''
  items.value = []
  total.value = 0
  page.value = 1
}

async function selectDevice(deviceId: string) {
  selectedDevice.value = deviceId
  page.value = 1
  await loadItems()
}

async function loadItems() {
  if (!selectedDevice.value) return
  itemsLoading.value = true
  try {
    const result = await fetchPrompts(selectedDevice.value, page.value, pageSize, searchText.value)
    items.value = result.items
    total.value = result.total
  } catch {
    message.error('加载日志列表失败')
  } finally {
    itemsLoading.value = false
  }
}

function onPageChange(p: number) {
  page.value = p
  loadItems()
}

function onSearch() {
  page.value = 1
  loadItems()
}

// ── Detail Modal ─────────────────────────────────────────────────────
const detailVisible = ref(false)
const detailLoading = ref(false)
const detailContent = ref('')
const detailTitle = ref('')

async function viewDetail(item: PromptItem) {
  detailTitle.value = item.original_user_message || item.filename
  detailVisible.value = true
  detailLoading.value = true
  detailContent.value = ''
  try {
    const result = await fetchPromptDetail(item.device_id, item.filename)
    detailContent.value = JSON.stringify(result.snapshot, null, 2)
  } catch {
    message.error('加载详情失败')
  } finally {
    detailLoading.value = false
  }
}

// ── Columns ──────────────────────────────────────────────────────────
const deviceColumns = [
  { title: '设备 ID', dataIndex: 'device_id', ellipsis: true },
  { title: '日志数', dataIndex: 'total_snapshots', width: 100 },
  { title: '最后模型', dataIndex: 'last_model', width: 160 },
  { title: '最后上传', dataIndex: 'last_snapshot_at', width: 180 },
  {
    title: '操作', width: 100,
    slots: { customRender: 'action' },
  },
]

const itemColumns = [
  { title: '用户消息', dataIndex: 'original_user_message', ellipsis: true, width: 240 },
  { title: '调用#', dataIndex: 'api_call_count', width: 70 },
  { title: '模型', dataIndex: 'model', width: 160 },
  {
    title: '回复', width: 80,
    slots: { customRender: 'response' },
  },
  {
    title: 'Tokens', width: 100,
    slots: { customRender: 'tokens' },
  },
  { title: '消息数', dataIndex: 'wire_message_count', width: 70 },
  { title: '时间', dataIndex: 'snapshot_at', width: 160 },
  {
    title: '操作', width: 80,
    slots: { customRender: 'action' },
  },
]

onMounted(loadDevices)
</script>

<template>
  <div>
    <!-- ── Device List ──────────────────────────────── -->
    <template v-if="!selectedDevice">
      <h2 style="margin-bottom:16px;">🧠 Prompt 日志</h2>
      <Table
        :columns="deviceColumns"
        :dataSource="devices"
        :loading="devicesLoading"
        :pagination="false"
        rowKey="device_id"
        size="middle"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'action'">
            <Button type="link" size="small" @click="selectDevice(record.device_id)">查看</Button>
          </template>
        </template>
      </Table>
    </template>

    <!-- ── Snapshot List ─────────────────────────────── -->
    <template v-else>
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px;">
        <Button @click="backToDevices"><ArrowLeftOutlined /> 返回</Button>
        <h2 style="margin:0;">设备 {{ selectedDevice }}</h2>
      </div>
      <Space style="margin-bottom:12px;">
        <Input.Search
          v-model:value="searchText"
          placeholder="搜索用户消息..."
          style="width:280px"
          @search="onSearch"
          allowClear
        />
      </Space>
      <Table
        :columns="itemColumns"
        :dataSource="items"
        :loading="itemsLoading"
        :pagination="{ current: page, pageSize, total, onChange: onPageChange, showSizeChanger: false }"
        rowKey="filename"
        size="middle"
      >
        <template #bodyCell="{ column, record }">
          <template v-if="column.key === 'response'">
            <Tag v-if="record.has_response" color="green">{{ record.finish_reason || '✅' }}</Tag>
            <span v-else style="color:#999;">—</span>
          </template>
          <template v-else-if="column.key === 'tokens'">
            {{ record.approx_tokens ? (record.approx_tokens / 1000).toFixed(0) + 'k' : '—' }}
          </template>
          <template v-else-if="column.key === 'action'">
            <Button type="link" size="small" @click="viewDetail(record as PromptItem)">详情</Button>
          </template>
        </template>
      </Table>
    </template>

    <!-- ── Detail Modal ──────────────────────────────── -->
    <Modal
      v-model:open="detailVisible"
      :title="detailTitle"
      width="1000px"
      :footer="null"
      destroyOnClose
    >
      <div v-if="detailLoading" style="text-align:center;padding:40px;">加载中...</div>
      <pre v-else style="
        background:#1e1e1e;color:#d4d4d4;border-radius:8px;padding:16px;
        font-size:12px;line-height:1.5;max-height:70vh;overflow:auto;
        white-space:pre-wrap;word-break:break-word;
      ">{{ detailContent }}</pre>
    </Modal>
  </div>
</template>
