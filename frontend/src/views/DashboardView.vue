<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Card, Row, Col, Statistic } from 'ant-design-vue'
import { CodeOutlined, BugOutlined, FileTextOutlined, CloudUploadOutlined } from '@ant-design/icons-vue'
import { fetchSkills } from '../api/skills'
import { fetchErrors } from '../api/errors'
import { fetchLogs } from '../api/logs'

const skillCount = ref(0)
const errorCount = ref(0)
const logCount = ref(0)

onMounted(async () => {
  try {
    const skills = await fetchSkills()
    skillCount.value = skills.length
  } catch { /* empty */ }
  try {
    const errors = await fetchErrors(1, 1)
    errorCount.value = errors.length > 0 ? 999 : 0 // just show if any exist
  } catch { /* empty */ }
})
</script>

<template>
  <div>
    <h2 style="margin-bottom:24px">仪表盘</h2>
    <Row :gutter="16">
      <Col :span="6">
        <Card hoverable>
          <Statistic title="技能总数" :value="skillCount">
            <template #prefix><CodeOutlined /></template>
          </Statistic>
        </Card>
      </Col>
      <Col :span="6">
        <Card hoverable>
          <Statistic title="错误报告" :value="errorCount" value-style="color:#cf1322">
            <template #prefix><BugOutlined /></template>
          </Statistic>
        </Card>
      </Col>
      <Col :span="6">
        <Card hoverable>
          <Statistic title="技能下载" :value="0">
            <template #prefix><CloudUploadOutlined /></template>
          </Statistic>
        </Card>
      </Col>
      <Col :span="6">
        <Card hoverable>
          <Statistic title="客户端日志" :value="logCount">
            <template #prefix><FileTextOutlined /></template>
          </Statistic>
        </Card>
      </Col>
    </Row>
  </div>
</template>
