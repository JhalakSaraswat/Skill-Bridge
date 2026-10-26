import axios from 'axios'

const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_BASE_URL ||
    'http://localhost:8000/api/v1',

  headers: {
    'Content-Type': 'application/json',
  },
})

// ============================================================
// ATTACH JWT TOKEN TO EVERY REQUEST
// ============================================================

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('sb_token')

    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }

    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// ============================================================
// HANDLE AUTHENTICATION ERRORS
// ============================================================

api.interceptors.response.use(
  (response) => {
    return response
  },

  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('sb_token')
      localStorage.removeItem('sb_user')

      const currentPath = window.location.pathname

      if (
        !currentPath.startsWith('/login') &&
        !currentPath.startsWith('/register')
      ) {
        window.location.href = '/login'
      }
    }

    return Promise.reject(error)
  }
)

export default api