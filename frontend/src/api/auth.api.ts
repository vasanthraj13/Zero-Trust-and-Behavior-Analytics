import { http } from './http'

export async function loginApi(username: string){
  const resp = await http.post('/auth/login', { username })
  return resp.data
}
