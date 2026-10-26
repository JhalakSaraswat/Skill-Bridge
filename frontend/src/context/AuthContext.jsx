
import { createContext, useContext, useState, useEffect } from 'react'
import api from '../api/axios'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const stored = localStorage.getItem('sb_user')
      return stored ? JSON.parse(stored) : null
    } catch {
      localStorage.removeItem('sb_user')
      return null
    }
  })

  const [loading, setLoading] = useState(true)

  const clearAuth = () => {
    localStorage.removeItem('sb_token')
    localStorage.removeItem('sb_user')
    setUser(null)
  }

  const saveAuth = async (token) => {
    if (!token) {
      throw new Error('The server did not return an access token.')
    }

    localStorage.setItem('sb_token', token)

    try {
      const response = await api.get('/auth/me')
      const authenticatedUser = response.data

      localStorage.setItem('sb_user', JSON.stringify(authenticatedUser))
      setUser(authenticatedUser)

      return authenticatedUser
    } catch (error) {
      clearAuth()
      throw error
    }
  }

  useEffect(() => {
    let cancelled = false

    const restoreSession = async () => {
      const token = localStorage.getItem('sb_token')

      if (!token) {
        if (!cancelled) {
          setUser(null)
          setLoading(false)
        }
        return
      }

      try {
        const response = await api.get('/auth/me')

        if (!cancelled) {
          setUser(response.data)
          localStorage.setItem('sb_user', JSON.stringify(response.data))
        }
      } catch {
        if (!cancelled) {
          clearAuth()
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    restoreSession()

    return () => {
      cancelled = true
    }
  }, [])

  const login = async (email, password) => {
    clearAuth()

    const response = await api.post('/auth/login', {
      email: email.trim().toLowerCase(),
      password,
    })

    return saveAuth(response.data.access_token)
  }

  // Registration only requests an OTP; it does not log the user in.
  const register = async (payload) => {
    const response = await api.post('/auth/register', payload)
    return response.data
  }

  // Verify the OTP, then save the access token returned by the backend.
  const verifyEmail = async (email, otp) => {
    const response = await api.post('/auth/verify-email', {
      email: email.trim().toLowerCase(),
      otp: otp.trim(),
    })

    return saveAuth(response.data.access_token)
  }

  const resendVerification = async (email) => {
    const response = await api.post('/auth/resend-verification', {
      email: email.trim().toLowerCase(),
    })

    return response.data
  }

  const logout = () => {
    clearAuth()
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        register,
        verifyEmail,
        resendVerification,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
