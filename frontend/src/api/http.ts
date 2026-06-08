import axios from 'axios'

const base = (import.meta.env.VITE_BACKEND_URL as string | undefined) || 'http://localhost:8000'

export const http = axios.create({
  baseURL: base + '/api',
  timeout: 5000,
})
