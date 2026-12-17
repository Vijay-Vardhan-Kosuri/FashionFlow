import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus, Power, Unlock } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Modal } from '@/components/ui/Modal'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage } from '@/utils/format'

export function UsersPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({
    email: '',
    first_name: '',
    last_name: '',
    phone: '',
    user_type: 'employee',
    password: 'Password@123',
    role_code: 'inventory_manager',
  })

  const { data: users = [] } = useQuery({
    queryKey: ['users'],
    queryFn: async () => unpackList<any>((await api.get('/accounts/users/', { params: { page_size: 100 } })).data),
  })
  const { data: roles = [] } = useQuery({
    queryKey: ['roles'],
    queryFn: async () => unpackList<any>((await api.get('/rbac/roles/', { params: { page_size: 50 } })).data),
  })

  const createUser = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/accounts/users/', {
        email: form.email,
        first_name: form.first_name,
        last_name: form.last_name,
        phone: form.phone,
        user_type: form.user_type,
        password: form.password,
        role_codes: [form.role_code],
      })
      setOpen(false)
      qc.invalidateQueries({ queryKey: ['users'] })
      showToast('User created and role assigned.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const toggleActive = async (id: number) => {
    try {
      await api.post(`/accounts/users/${id}/toggle-active/`)
      qc.invalidateQueries({ queryKey: ['users'] })
      showToast('Account status updated.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const unlockUser = async (id: number) => {
    try {
      await api.post(`/accounts/users/${id}/unlock/`)
      qc.invalidateQueries({ queryKey: ['users'] })
      showToast('Account unlocked.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Users & Staff"
        subtitle="Create accounts, assign roles, activate/deactivate users, and unlock accounts."
        actions={
          <PermissionGate permission="users.manage">
            <button type="button" onClick={() => setOpen(true)} className="btn-primary text-xs">
              <Plus className="h-3.5 w-3.5" /> Add User
            </button>
          </PermissionGate>
        }
      />

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">User</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Roles</th>
                <th className="px-4 py-3">Failed Logins</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u: any) => (
                <tr key={u.id}>
                  <td className="px-4 py-3">
                    <p className="font-medium text-slate-900">{u.full_name}</p>
                    <p className="text-[11px] text-slate-500">{u.email}</p>
                  </td>
                  <td className="px-4 py-3 capitalize">{u.user_type}</td>
                  <td className="px-4 py-3">
                    <div className="flex flex-wrap gap-1">
                      {u.roles?.map((r: any) => (
                        <span key={r.role__code} className="rounded bg-slate-100 border border-slate-200 px-1.5 py-0.5 text-[11px]">
                          {r.role__name}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td className="px-4 py-3">{u.failed_login_attempts || 0}</td>
                  <td className="px-4 py-3"><StatusBadge status={u.is_active ? 'active' : 'inactive'} /></td>
                  <td className="px-4 py-3 text-right space-x-1">
                    <PermissionGate permission="users.manage">
                      <button type="button" title="Toggle Active" onClick={() => toggleActive(u.id)} className="p-1.5 rounded text-slate-600 hover:bg-slate-100">
                        <Power className="h-3.5 w-3.5" />
                      </button>
                      {(u.failed_login_attempts > 0 || u.locked_until) && (
                        <button type="button" title="Unlock Account" onClick={() => unlockUser(u.id)} className="p-1.5 rounded text-blue-600 hover:bg-blue-50">
                          <Unlock className="h-3.5 w-3.5" />
                        </button>
                      )}
                    </PermissionGate>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="Create User Account">
        <form onSubmit={createUser} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div><label className="label">First Name</label><input className="input" required value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} /></div>
            <div><label className="label">Last Name</label><input className="input" required value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} /></div>
          </div>
          <div><label className="label">Email</label><input type="email" className="input" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /></div>
          <div className="grid grid-cols-2 gap-3">
            <div><label className="label">User Type</label>
              <select className="input" value={form.user_type} onChange={(e) => setForm({ ...form, user_type: e.target.value })}>
                <option value="employee">Employee</option>
                <option value="warehouse">Warehouse Staff</option>
                <option value="supplier">Supplier</option>
                <option value="customer">Customer</option>
                <option value="admin">Admin</option>
              </select>
            </div>
            <div><label className="label">Role</label>
              <select className="input" value={form.role_code} onChange={(e) => setForm({ ...form, role_code: e.target.value })}>
                {roles.map((r: any) => <option key={r.code} value={r.code}>{r.name}</option>)}
              </select>
            </div>
          </div>
          <div><label className="label">Temporary Password</label><input type="password" required minLength={8} className="input" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} /></div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Create User</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
