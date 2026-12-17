import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { formatDateTime } from '@/utils/format'

export function AuditLogsPage() {
  const [moduleFilter, setModuleFilter] = useState('')
  const [actionFilter, setActionFilter] = useState('')

  const { data: logs = [] } = useQuery({
    queryKey: ['audit-logs', moduleFilter, actionFilter],
    queryFn: async () =>
      unpackList<any>(
        (await api.get('/audit/logs/', { params: { module: moduleFilter || undefined, action: actionFilter || undefined, page_size: 100 } })).data
      ),
  })

  return (
    <div className="space-y-5">
      <PageHeader title="Audit Logs" subtitle="Immutable trail of logins, permission changes, stock adjustments, orders, and exports." />

      <div className="card p-3 flex flex-wrap gap-3">
        <select className="input sm:w-44" value={moduleFilter} onChange={(e) => setModuleFilter(e.target.value)}>
          <option value="">All Modules</option>
          <option value="authentication">Authentication</option>
          <option value="rbac">RBAC</option>
          <option value="products">Products</option>
          <option value="inventory">Inventory</option>
          <option value="procurement">Procurement</option>
          <option value="orders">Orders</option>
          <option value="returns">Returns</option>
          <option value="reports">Reports</option>
        </select>
        <select className="input sm:w-44" value={actionFilter} onChange={(e) => setActionFilter(e.target.value)}>
          <option value="">All Actions</option>
          <option value="login">Login</option>
          <option value="login_failed">Failed Login</option>
          <option value="create">Create</option>
          <option value="update">Update</option>
          <option value="adjust">Adjust</option>
          <option value="unauthorized">Unauthorized Attempt</option>
          <option value="role_change">Role Change</option>
          <option value="permission_change">Permission Change</option>
        </select>
      </div>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Timestamp</th>
                <th className="px-4 py-3">User</th>
                <th className="px-4 py-3">Module</th>
                <th className="px-4 py-3">Action</th>
                <th className="px-4 py-3">Description</th>
                <th className="px-4 py-3">IP</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {logs.map((l: any) => (
                <tr key={l.id}>
                  <td className="px-4 py-2.5 text-slate-500 whitespace-nowrap">{formatDateTime(l.timestamp)}</td>
                  <td className="px-4 py-2.5 font-medium text-slate-900">{l.user_email || 'System'}</td>
                  <td className="px-4 py-2.5 capitalize">{l.module}</td>
                  <td className="px-4 py-2.5">
                    <span className={`rounded px-1.5 py-0.5 text-[11px] font-medium ${l.action === 'unauthorized' || l.action === 'login_failed' ? 'bg-red-50 text-red-700' : 'bg-slate-100 text-slate-700'}`}>
                      {l.action}
                    </span>
                  </td>
                  <td className="px-4 py-2.5 text-slate-700">{l.description}</td>
                  <td className="px-4 py-2.5 font-mono text-slate-500">{l.ip_address || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
