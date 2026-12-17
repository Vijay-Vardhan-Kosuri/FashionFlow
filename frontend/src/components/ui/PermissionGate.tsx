import React from 'react'
import { useAuth } from '@/context/AuthContext'

interface PermissionGateProps {
  permission: string
  fallback?: React.ReactNode
  children: React.ReactNode
}

export function PermissionGate({ permission, fallback = null, children }: PermissionGateProps) {
  const { hasPermission } = useAuth()
  if (!hasPermission(permission)) return <>{fallback}</>
  return <>{children}</>
}
