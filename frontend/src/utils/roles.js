export const ROLES = {
  STUDENT: 'student',
  COMPANY: 'company',
  ADMIN: 'admin',
  FACULTY: 'faculty',
}

export function homeForRole(role) {
  switch (role) {
    case ROLES.STUDENT: return '/student/dashboard'
    case ROLES.COMPANY: return '/company/dashboard'
    case ROLES.ADMIN: return '/admin/dashboard'
    case ROLES.FACULTY: return '/faculty/dashboard'
    default: return '/'
  }
}
