import { useAuth } from '@/context/AuthContext'

export function usePermissions() {
  const { user, hasPermission, hasAnyPermission } = useAuth()
  const isSuperAdmin =
    Boolean(user?.is_superuser) || Boolean(user?.roles?.some((r) => r.role__code === 'super_admin'))
  return { hasPermission, hasAnyPermission, isSuperAdmin }
}
