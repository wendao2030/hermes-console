<script setup lang="ts">
import { ref, onMounted, h } from 'vue'
import { Table, Button, Modal, Tag, Input, Space, message, Descriptions } from 'ant-design-vue'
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

// ── Level 2: Snapshot list ──────────────────────────────────────────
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
  searchText.value = ''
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

function onPageChange(p: number) { page.value = p; loadItems() }
function onSearch() { page.value = 1; loadItems() }

// ── Detail Modal ─────────────────────────────────────────────────────
const detailVisible = ref(false)
const detailLoading = ref(false)
const detailData = ref<any>(null)

async function viewDetail(item: PromptItem) {
  detailVisible.value = true
  detailLoading.value = true
  detailData.value = null
  try {
    const result = await fetchPromptDetail(item.device_id, item.filename)
    detailData.value = result.snapshot
  } catch {
    message.error('加载详情失败')
  } finally {
    detailLoading.value = false
  }
}

function formatJSON(obj: any): string {
  try { return JSON.stringify(obj, null, 2) } catch { return String(obj) }
}

// ── Columns ──────────────────────────────────────────────────────────
const deviceColumns = [
  { title: '设备 ID', dataIndex: 'device_id', ellipsis: true },
  { title: '日志数', dataIndex: 'total_snapshots', width: 80 },
  { title: '模型', dataIndex: 'last_model', width: 160 },
  { title: '最后同步', dataIndex: 'last_snapshot_at', width: 170 },
  {
    title: '操作',
    key: 'action',
    width: 120,
    customRender: ({ record }: { record: DeviceSummary }) =>
      h(Button, { type: 'primary', size: 'small', onClick: () => selectDevice(record.device_id) }, () => '查看日志'),
  },
]

const itemColumns = [
  { title: '用户消息', dataIndex: 'original_user_message', ellipsis: true, width: 220 },
  { title: '#', dataIndex: 'api_call_count', width: 50 },
  { title: '模型', dataIndex: 'model', width: 150 },
  {
    title: '回复',
    key: 'response',
    width: 80,
    customRender: ({ record }: { record: PromptItem }) =>
      record.has_response
        ? h(Tag, { color: 'green' }, () => record.finish_reason || 'OK')
        : h('span', { style: 'color:#ccc;' }, '—'),
  },
  {
    title: 'Tokens',
    key: 'tokens',
    width: 80,
    customRender: ({ record }: { record: PromptItem }) =>
      record.approx_tokens ? `${(record.approx_tokens / 1000).toFixed(0)}k` : '—',
  },
  { title: '消息', dataIndex: 'wire_message_count', width: 55 },
  { title: '时间', dataIndex: 'snapshot_at', width: 160 },
  {
    title: '操作',
    key: 'action',
    width: 100,
    customRender: ({ record }: { record: PromptItem }) =>
      h(Button, { type: 'link', size: 'small', onClick: () => viewDetail(record) }, () => '查看详情'),
  },
]

onMounted(loadDevices)
</script>

<template>
  <div>
    <!-- ════ Device List ═══════════════════════════════════════ -->
    <template v-if="!selectedDevice">
      <h2 style="margin-bottom:16px;">🧠 Prompt 日志</h2>
      <Table
        :columns="deviceColumns" :dataSource="devices" :loading="devicesLoading"
        :pagination="false" rowKey="device_id" size="middle"
      />
      <div v-if="!devicesLoading && devices.length === 0" style="text-align:center;padding:60px;color:#999;">
        暂无设备数据。请在 Hermes 客户端设置中点击"同步 Prompt 到服务器"。
      </div>
    </template>

    <!-- ════ Snapshot List ═══════════════════════════════════════ -->
    <template v-else>
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:16px;">
        <Button @click="backToDevices"><ArrowLeftOutlined /> 返回设备列表</Button>
        <h2 style="margin:0;">设备 {{ selectedDevice.substring(0, 8) }}...</h2>
        <Tag>{{ total }} 条日志</Tag>
      </div>
      <Space style="margin-bottom:12px;">
        <Input.Search v-model:value="searchText" placeholder="搜索用户消息或模型..."
          style="width:280px" @search="onSearch" allowClear />
      </Space>
      <Table
        :columns="itemColumns" :dataSource="items" :loading="itemsLoading"
        :pagination="{ current: page, pageSize, total, onChange: onPageChange, showSizeChanger: false }"
        rowKey="filename" size="middle"
      />
    </template>

    <!-- ════ Detail Modal ═══════════════════════════════════════ -->
    <Modal v-model:open="detailVisible" title="Prompt 详情" width="1000px" :footer="null" destroyOnClose>
      <div v-if="detailLoading" style="text-align:center;padding:40px;">加载中...</div>
      <div v-else-if="detailData" style="max-height:70vh;overflow-y:auto;">
        <!-- Metadata -->
        <Descriptions bordered size="small" :column="3" style="margin-bottom:12px;">
          <Descriptions.Item label="模型">{{ detailData.model }}</Descriptions.Item>
          <Descriptions.Item label="会话">{{ detailData.session_id }}</Descriptions.Item>
          <Descriptions.Item label="调用#">{{ detailData.api_call_count }}</Descriptions.Item>
          <Descriptions.Item label="Tokens">{{ detailData.approx_tokens?.toLocaleString() }}</Descriptions.Item>
          <Descriptions.Item label="消息数">{{ detailData.wire_message_count }}</Descriptions.Item>
          <Descriptions.Item label="工具数">{{ detailData.tool_count }}</Descriptions.Item>
          <Descriptions.Item label="时间">{{ detailData.created_at }}</Descriptions.Item>
          <Descriptions.Item label="用户消息" :span="2">{{ detailData.original_user_message }}</Descriptions.Item>
        </Descriptions>

        <!-- Response -->
        <div v-if="detailData.response" style="margin-bottom:12px;">
          <h4 style="color:#2d7a4b;margin-bottom:4px;">
            📥 LLM 回复
            <Tag color="green" style="margin-left:8px;">{{ detailData.response.finish_reason }}</Tag>
            <span style="font-size:11px;color:#999;">{{ detailData.response.model }}</span>
            <span v-if="detailData.response.duration_ms" style="font-size:11px;color:#999;margin-left:8px;">
              {{ (detailData.response.duration_ms/1000).toFixed(1) }}s
            </span>
          </h4>
          <pre style="background:#1a2e1a;color:#d4f5d4;border-radius:6px;padding:12px;
            font-size:12px;line-height:1.5;max-height:180px;overflow:auto;
            white-space:pre-wrap;word-break:break-word;"
          >{{ detailData.response.content || '(无文本)' }}</pre>
          <!-- Tool calls -->
          <div v-if="detailData.response.tool_calls?.length" style="margin-top:8px;">
            <div style="font-size:12px;color:#c8a45a;margin-bottom:4px;">
              🔧 调用了 {{ detailData.response.tool_calls.length }} 个工具：
            </div>
            <div v-for="(tc, i) in detailData.response.tool_calls" :key="i"
              style="background:rgba(200,164,90,0.08);border:1px solid rgba(200,164,90,0.2);
                border-radius:6px;padding:8px 12px;margin-bottom:6px;">
              <strong style="font-size:12px;">{{ tc.function?.name || '?' }}</strong>
              <span style="font-size:10px;color:#999;margin-left:8px;">id: {{ tc.id }}</span>
              <pre style="font-size:11px;color:#666;margin:4px 0 0;max-height:120px;overflow:auto;"
              >{{ formatJSON(tc.function?.arguments ? JSON.parse(tc.function.arguments) : {}) }}</pre>
            </div>
          </div>
        </div>

        <!-- Full Messages -->
        <details style="margin-bottom:12px;">
          <summary style="cursor:pointer;font-size:13px;color:#9b7b3e;">
            📤 发给 LLM 的完整 Prompt（{{ detailData.messages?.length || 0 }} 条消息）
          </summary>
          <pre style="background:#1e1e1e;color:#d4d4d4;border-radius:6px;padding:12px;
            font-size:12px;line-height:1.5;max-height:50vh;overflow:auto;
            white-space:pre-wrap;word-break:break-word;margin-top:8px;"
          >{{ formatJSON(detailData.messages) }}</pre>
        </details>

        <!-- API kwargs -->
        <details>
          <summary style="cursor:pointer;font-size:13px;color:#9b7b3e;">⚙️ API 请求参数</summary>
          <pre style="background:#1e1e1e;color:#d4d4d4;border-radius:6px;padding:12px;
            font-size:12px;line-height:1.5;max-height:300px;overflow:auto;
            white-space:pre-wrap;word-break:break-word;margin-top:8px;"
          >{{ formatJSON(detailData.api_kwargs) }}</pre>
        </details>
      </div>
    </Modal>
  </div>
</template>
