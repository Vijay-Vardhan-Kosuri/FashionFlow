import React from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { ShieldAlert } from 'lucide-react'
import { useAuth } from '@/context/AuthContext'
import { LoadingState } from '@/components/ui/EmptyState'

export function ProtectedRoute({
  children,
  permission,
}: {
  children: React.ReactNode
  permission?: string
}) {
  const { user, loading, hasPermission } = useAuth()
  const location = useLocation()

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <LoadingState label="Checking session..." />
      </div>
    )
  }
  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />
  }
  if (permission && !hasPermission(permission)) {
    return (
      <div className="card p-10 text-center max-w-md mx-auto mt-12">
        <ShieldAlert className="h-8 w-8 text-red-600 mx-auto mb-3" />
        <h2 className="text-base font-semibold text-slate-900">Access Denied</h2>
        <p className="mt-1 text-xs text-slate-500">
          Your role does not have the required permission (<code className="bg-slate-100 px-1 rounded">{permission}</code>) to view this page.
        </p>
      </div>
    )
  }
  return <>{children}</>
}
