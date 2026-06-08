import { http } from './http'

export async function listSessions(){
  const resp = await http.get('/session/list')
  return resp.data
}
