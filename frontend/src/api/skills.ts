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

export async function fetchSkills(): Promise<SkillItem[]> {
  const { data } = await client.get('/skills/square')
  return data
}

export async function uploadSkill(form: FormData): Promise<void> {
  await client.post('/skills/admin', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export async function deleteSkill(id: number): Promise<void> {
  await client.delete(`/skills/admin/${id}`)
}
