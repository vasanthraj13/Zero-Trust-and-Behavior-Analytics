import { http } from './http'

export async function fetchAlerts(){
  const resp = await http.get('/alerts/recent')
  return resp.data
}
