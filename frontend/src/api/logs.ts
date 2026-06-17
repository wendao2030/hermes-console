import client from './client'

export interface ClientLog {
  id: number
  device_id: string
  log_level: string
  message: string
  created_at: string
}

export async function fetchLogs(params: {
  page: number
  page_size: number
  device_id?: string
  level?: string
}): Promise<ClientLog[]> {
  const { data } = await client.get('/logs/admin', { params })
  return data
}
