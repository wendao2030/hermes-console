import client from './client'

export interface AdminInfo {
  id: number
  username: string
}

export interface TokenResp {
  access_token: string
  token_type: string
}

export async function loginApi(username: string, password: string): Promise<TokenResp> {
  const { data } = await client.post('/admin/login', { username, password })
  return data
}

export async function refreshApi(): Promise<TokenResp> {
  const { data } = await client.post('/admin/refresh')
  return data
}

export async function fetchMeApi(): Promise<AdminInfo> {
  const { data } = await client.get('/admin/me')
  return data
}
