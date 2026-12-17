import React, { useEffect, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Save, ShieldCheck } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage } from '@/utils/format'

export function RbacPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [selectedRoleId, setSelectedRoleId] = useState<number | null>(null)
  const [checked, setChecked] = useState<string[]>([])

  const { data: roles = [] } = useQuery({
    queryKey: ['roles'],
    queryFn: async () => unpackList<any>((await api.get('/rbac/roles/', { params: { page_size: 50 } })).data),
  })
  const { data: permissions = [] } = useQuery({
    queryKey: ['permissions'],
    queryFn: async () => unpackList<any>((await api.get('/rbac/permissions/')).data),
  })

  useEffect(() => {
    if (!selectedRoleId && roles.length > 0) {
      setSelectedRoleId(roles[0].id)
      setChecked((roles[0].permissions || []).map((p: any) => p.code))
    }
  }, [roles, selectedRoleId])

  const selectedRole = roles.find((r: any) => r.id === selectedRoleId)

  const selectRole = (role: any) => {
    setSelectedRoleId(role.id)
    setChecked((role.permissions || []).map((p: any) => p.code))
  }

  const togglePerm = (code: string) => {
    setChecked((prev) => (prev.includes(code) ? prev.filter((c) => c !== code) : [...prev, code]))
  }

  const savePermissions = async () => {
    if (!selectedRole) return
    try {
      await api.post(`/rbac/roles/${selectedRole.id}/set-permissions/`, { permission_codes: checked })
      qc.invalidateQueries({ queryKey: ['roles'] })
      showToast(`Updated permissions for ${selectedRole.name}.`)
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const modules = Array.from(new Set(permissions.map((p: any) => p.module))) as string[]

  return (
    <div className="space-y-5">
      <PageHeader
        title="Roles & Permissions (RBAC)"
        subtitle="Centralized access control across all 16 FashionFlow system roles."
      />

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="card overflow-hidden h-fit">
          <div className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-900">
            System Roles ({roles.length})
          </div>
          <div className="divide-y divide-slate-100 max-h-[600px] overflow-y-auto">
            {roles.map((r: any) => (
              <button
                key={r.id}
                type="button"
                onClick={() => selectRole(r)}
                className={`w-full text-left px-4 py-3 text-xs transition-colors ${
                  r.id === selectedRoleId ? 'bg-slate-900 text-white' : 'hover:bg-slate-50 text-slate-800'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold flex items-center gap-1.5">
                    <ShieldCheck className="h-3.5 w-3.5" /> {r.name}
                  </span>
                  <span className={`text-[11px] ${r.id === selectedRoleId ? 'text-slate-300' : 'text-slate-400'}`}>
                    {r.permissions?.length || 0} perms
                  </span>
                </div>
                <p className={`mt-0.5 text-[11px] line-clamp-1 ${r.id === selectedRoleId ? 'text-slate-300' : 'text-slate-500'}`}>
                  {r.description}
                </p>
              </button>
            ))}
          </div>
        </div>

        <div className="lg:col-span-2 card p-5 space-y-4">
          {selectedRole && (
            <>
              <div className="flex items-center justify-between border-b border-slate-200 pb-3">
                <div>
                  <h2 className="text-sm font-semibold text-slate-900">{selectedRole.name}</h2>
                  <p className="text-xs text-slate-500">{selectedRole.description}</p>
                </div>
                <PermissionGate permission="roles.manage">
                  {selectedRole.code !== 'super_admin' ? (
                    <button type="button" onClick={savePermissions} className="btn-primary text-xs">
                      <Save className="h-3.5 w-3.5" /> Save Permissions
                    </button>
                  ) : (
                    <span className="text-[11px] bg-slate-100 border border-slate-200 rounded px-2 py-1 text-slate-600">
                      Unrestricted System Authority
                    </span>
                  )}
                </PermissionGate>
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                {modules.map((mod) => (
                  <div key={mod} className="border border-slate-200 rounded-md p-3">
                    <p className="text-xs font-semibold uppercase tracking-wide text-slate-700 mb-2">{mod}</p>
                    <div className="space-y-1.5">
                      {permissions
                        .filter((p: any) => p.module === mod)
                        .map((p: any) => (
                          <label key={p.code} className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
                            <input
                              type="checkbox"
                              disabled={selectedRole.code === 'super_admin'}
                              checked={selectedRole.code === 'super_admin' || checked.includes(p.code)}
                              onChange={() => togglePerm(p.code)}
                              className="h-3.5 w-3.5 rounded border-slate-300 text-slate-900"
                            />
                            <span>{p.name}</span>
                          </label>
                        ))}
                    </div>
                  </div>
                ))}
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
