import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { homeForRole } from '../utils/roles'

export default function RoleRoute({ allowed }) {
  const { user } = useAuth()
  if (!user) return <Navigate to="/login" replace />
  if (!allowed.includes(user.role)) return <Navigate to={homeForRole(user.role)} replace />
  return <Outlet />
}
