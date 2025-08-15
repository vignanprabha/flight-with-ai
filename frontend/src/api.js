import axios from 'axios'
const api = axios.create({ baseURL: '' }) // proxied via vite dev server

export const startSession = async (display_name, level, image_count) => {
  const { data } = await api.post('/api/session', { display_name, level, image_count })
  return data
}

export const submitAll = async (sessionId, items) => {
  const { data } = await api.post(`/api/session/${sessionId}/submit_all`, { items })
  return data
}

export const getSessionStatus = async (sessionId) => {
  const { data } = await api.get(`/api/session/${sessionId}/status`)
  return data
}

export const getLeaderboard = async (level, limit=50) => {
  const { data } = await api.get(`/api/leaderboard?level=${level}&limit=${limit}`)
  return data
}
