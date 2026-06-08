import { http } from './http'

export async function decisionApi(user: string, resource: string){
  const resp = await http.get('/access/decision', { params: { user, resource } })
  return resp.data
}
