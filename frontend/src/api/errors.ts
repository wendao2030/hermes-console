import client from './client'

export interface ErrorReport {
  id: number
  device_id: string
  error_type: string
  message: string
  stack_trace: string
  client_version: string
  os_info: string
  created_at: string
}

export async function fetchErrors(page: number, pageSize: number): Promise<ErrorReport[]> {
  const { data } = await client.get('/errors/admin', { params: { page, page_size: pageSize } })
  return data
}
