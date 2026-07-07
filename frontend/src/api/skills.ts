import client from './client'

export interface SkillItem {
  id: number
  name: string
  title: string
  category: string
  description: string
  version: string
  downloads: number
}

export async function fetchSkills(page = 1, size = 20, search = ''): Promise<{ items: SkillItem[]; total: number }> {
  const params: any = { page, size }
  if (search) params.search = search
  const { data, headers } = await client.get('/skills/square', { params })
  return { items: data || [], total: parseInt(headers['x-total-count'] || '0') }
}

export async function uploadSkill(form: FormData): Promise<void> {
  await client.post('/skills/admin', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export async function deleteSkill(id: number): Promise<void> {
  await client.delete(`/skills/admin/${id}`)
}
