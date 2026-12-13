import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    if (error.response?.status === 401) {
      const refreshToken = localStorage.getItem('refresh_token')
      if (refreshToken) {
        try {
          const response = await axios.post('/api/v1/token/refresh/', {
            refresh: refreshToken,
          })
          localStorage.setItem('token', response.data.access)
          error.config.headers.Authorization = `Bearer ${response.data.access}`
          return api(error.config)
        } catch {
          localStorage.removeItem('token')
          localStorage.removeItem('refresh_token')
          window.location.href = '/'
        }
      }
    }
    return Promise.reject(error)
  }
)

export default api
