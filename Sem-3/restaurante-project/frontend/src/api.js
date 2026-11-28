import axios from 'axios'

// Centraliza la URL base; puede cambiarse con VITE_API_URL si Django usa otro puerto.
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8010/api/',
  timeout: 10000,
})

export const TOKEN_KEY = 'restaurante_auth_token'

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem(TOKEN_KEY)
  if (token) config.headers.Authorization = `Token ${token}`
  return config
})

api.interceptors.response.use(
  (respuesta) => respuesta,
  (error) => {
    if (error.response?.status === 401 && !error.config?.url?.includes('login/')) {
      sessionStorage.removeItem(TOKEN_KEY)
      window.dispatchEvent(new Event('auth:logout'))
    }
    return Promise.reject(error)
  },
)

export default api
