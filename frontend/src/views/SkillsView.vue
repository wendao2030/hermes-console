<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Table, Button, Modal, Tag, Popconfirm, Input, Space, message, Upload } from 'ant-design-vue'
import { PlusOutlined, InboxOutlined, DeleteOutlined } from '@ant-design/icons-vue'
import type { SkillItem } from '../api/skills'
import { fetchSkills, deleteSkill } from '../api/skills'
import client from '../api/client'

const skills = ref<SkillItem[]>([])
const loading = ref(false)
const showUpload = ref(false)
const uploading = ref(false)
const uploadResults = ref<any[]>([])
const fileList = ref<any[]>([])

// Search filters
const searchName = ref('')
const searchTitle = ref('')
const searchCategory = ref('')

const filteredSkills = computed(() => {
  let list = skills.value
  const n = searchName.value.trim().toLowerCase()
  const t = searchTitle.value.trim().toLowerCase()
  const c = searchCategory.value.trim().toLowerCase()
  if (n) list = list.filter(s => (s.name || '').toLowerCase().includes(n))
  if (t) list = list.filter(s => (s.title || '').toLowerCase().includes(t))
  if (c) list = list.filter(s => (s.category || '').toLowerCase().includes(c))
  return list
})

const columns = [
  { title: '标识', dataIndex: 'name', key: 'name', width: 160 },
  { title: '标题', dataIndex: 'title', key: 'title', width: 200 },
  { title: '分类', dataIndex: 'category', key: 'category', width: 100 },
  { title: '版本', dataIndex: 'version', key: 'version', width: 100 },
  { title: '下载', dataIndex: 'downloads', key: 'downloads', width: 80 },
  { title: '操作', key: 'action', width: 120 },
]

async function loadSkills() {
  loading.value = true
  try { skills.value = await fetchSkills() } catch { /* ok */ }
  loading.value = false
}

async function handleBatchUpload() {
  if (!fileList.value.length) { message.warning('请选择文件'); return }
  uploading.value = true
  uploadResults.value = []
  const fd = new FormData()
  for (const f of fileList.value) {
    fd.append('files', f.originFileObj as File)
  }
  try {
    const { data } = await client.post('/skills/admin/batch', fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    uploadResults.value = data.results || []
    const ok = uploadResults.value.filter((r: any) => r.ok).length
    const fail = uploadResults.value.length - ok
    if (fail) message.warning(`${ok} 个成功, ${fail} 个失败`)
    else message.success(`全部 ${ok} 个上传成功`)
    if (ok) { fileList.value = []; loadSkills() }
  } catch (e: any) {
    message.error('上传失败')
  }
  uploading.value = false
}

async function handleDelete(id: number) { await deleteSkill(id); message.success('已删除'); loadSkills() }

onMounted(loadSkills)
</script>

<template>
  <div>
    <div class="page-header">
      <h2 style="margin:0">技能管理 <span style="font-size:14px;color:#999;font-weight:400">共 {{ skills.length }} 个技能</span></h2>
      <Button type="primary" @click="showUpload = true"><PlusOutlined /> 批量上传</Button>
    </div>

    <Space style="margin-bottom:16px;" size="middle">
      <Input v-model:value="searchName" placeholder="搜索标识..." allowClear style="width:160px" />
      <Input v-model:value="searchTitle" placeholder="搜索标题..." allowClear style="width:180px" />
      <Input v-model:value="searchCategory" placeholder="搜索分类..." allowClear style="width:140px" />
      <span v-if="filteredSkills.length !== skills.length" style="font-size:12px;color:#999;">
        筛选: {{ filteredSkills.length }} / {{ skills.length }}
      </span>
    </Space>

    <Table :columns="columns" :dataSource="filteredSkills" :loading="loading" rowKey="id"
      :pagination="{ pageSize: 20 }">
      <template #bodyCell="{ column, record }">
        <template v-if="column.key === 'action'">
          <Popconfirm title="确定删除？" @confirm="handleDelete(record.id)">
            <Button type="link" danger size="small"><DeleteOutlined /></Button>
          </Popconfirm>
        </template>
      </template>
    </Table>

    <Modal v-model:open="showUpload" title="批量上传技能" width="600px" :footer="null">
      <p style="color:#666;margin-bottom:16px">拖拽或选择多个技能 ZIP 包，系统自动从 SKILL.md 提取信息</p>

      <Upload.Dragger
        v-model:file-list="fileList"
        multiple
        accept=".zip"
        :before-upload="() => false"
      >
        <p class="ant-upload-drag-icon"><InboxOutlined /></p>
        <p>点击或拖拽技能 ZIP 文件到此区域</p>
        <p style="color:#999;font-size:12px">支持批量上传，每个文件不超过 50MB</p>
      </Upload.Dragger>

      <div v-if="uploadResults.length" style="margin-top:16px;max-height:200px;overflow:auto">
        <div v-for="r in uploadResults" :key="r.filename"
          style="padding:8px 0;border-bottom:1px solid #f0f0f0;font-size:13px">
          <Tag :color="r.ok ? 'green' : 'red'">{{ r.ok ? '✓' : '✗' }}</Tag>
          {{ r.filename }}
          <span v-if="r.ok" style="color:#999"> → {{ r.name }} {{ r.title ? '- ' + r.title : '' }}</span>
          <span v-else style="color:#f5222d"> {{ r.error }}</span>
        </div>
      </div>

      <div style="margin-top:20px;text-align:right">
        <Button @click="showUpload = false" style="margin-right:8px">关闭</Button>
        <Button type="primary" :loading="uploading" :disabled="!fileList.length" @click="handleBatchUpload">
          开始上传 ({{ fileList.length }} 个)
        </Button>
      </div>
    </Modal>
  </div>
</template>

<style scoped>
.page-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:20px; }
</style>
