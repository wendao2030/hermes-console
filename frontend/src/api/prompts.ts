import client from './client'

export interface DeviceSummary {
  device_id: string
  total_snapshots: number
  last_snapshot_at: string
  last_model: string
}

export interface PromptItem {
  filename: string
  device_id: string
  session_id: string
  model: string
  original_user_message: string
  api_call_count: number
  approx_tokens: number
  wire_message_count: number
  tool_count: number
  has_response: boolean
  finish_reason: string
  response_tool_call_count: number
  snapshot_at: string
  file_size: number
}

export async function fetchDevices(): Promise<DeviceSummary[]> {
  const { data } = await client.get('/admin/prompts/devices')
  return data.devices || []
}

export async function fetchPrompts(
  deviceId: string,
  page = 1,
  size = 20,
  search = '',
): Promise<{ total: number; page: number; items: PromptItem[] }> {
  const { data } = await client.get('/admin/prompts', {
    params: { device_id: deviceId, page, size, search: search || undefined },
  })
  return data
}

export async function fetchPromptDetail(
  deviceId: string,
  filename: string,
): Promise<{ device_id: string; filename: string; snapshot: any }> {
  const { data } = await client.get('/admin/prompts/detail', {
    params: { device_id: deviceId, filename },
  })
  return data
}
