import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { PageHeader } from '@/components/ui/PageHeader'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { useAuth } from '@/context/AuthContext'
import { useToast } from '@/context/ToastContext'
import { api, unpackList } from '@/services/api'
import { extractErrorMessage, formatDateTime } from '@/utils/format'

export function ProfilePage() {
  const { user, refreshUser } = useAuth()
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [profile, setProfile] = useState({
    first_name: user?.first_name || '',
    last_name: user?.last_name || '',
    phone: user?.phone || '',
  })
  const [passwords, setPasswords] = useState({
    current_password: '',
    new_password: '',
    confirm_password: '',
  })

  const { data: history = [] } = useQuery({
    queryKey: ['my-login-history'],
    queryFn: async () => unpackList<any>((await api.get('/auth/login-history/')).data),
  })

  const { data: sessions = [] } = useQuery({
    queryKey: ['my-sessions'],
    queryFn: async () => unpackList<any>((await api.get('/auth/sessions/')).data),
  })

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.patch('/auth/me/', profile)
      await refreshUser()
      showToast('Profile updated.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const changePassword = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/auth/change-password/', passwords)
      setPasswords({ current_password: '', new_password: '', confirm_password: '' })
      showToast('Password changed successfully.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const revokeSession = async (id: number) => {
    try {
      await api.post(`/auth/sessions/${id}/revoke/`)
      qc.invalidateQueries({ queryKey: ['my-sessions'] })
      showToast('Session revoked.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title="My Profile & Security" subtitle="Manage personal details, password, active sessions, and login history." />

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Profile Details</h2>
          <form onSubmit={saveProfile} className="space-y-3">
            <div>
              <label className="label">Email</label>
              <input className="input" disabled value={user?.email || ''} />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label">First Name</label>
                <input className="input" value={profile.first_name} onChange={(e) => setProfile({ ...profile, first_name: e.target.value })} />
              </div>
              <div>
                <label className="label">Last Name</label>
                <input className="input" value={profile.last_name} onChange={(e) => setProfile({ ...profile, last_name: e.target.value })} />
              </div>
            </div>
            <div>
              <label className="label">Phone</label>
              <input className="input" value={profile.phone} onChange={(e) => setProfile({ ...profile, phone: e.target.value })} />
            </div>
            <div>
              <label className="label">Assigned Roles</label>
              <div className="flex flex-wrap gap-1.5">
                {user?.roles?.map((r) => (
                  <span key={r.role__code} className="rounded bg-slate-100 border border-slate-200 px-2 py-0.5 text-xs font-medium text-slate-700">
                    {r.role__name}
                  </span>
                ))}
              </div>
            </div>
            <button type="submit" className="btn-primary">Save Profile</button>
          </form>
        </div>

        <div className="card p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Change Password</h2>
          <form onSubmit={changePassword} className="space-y-3">
            <div>
              <label className="label">Current Password</label>
              <input type="password" required className="input" value={passwords.current_password} onChange={(e) => setPasswords({ ...passwords, current_password: e.target.value })} />
            </div>
            <div>
              <label className="label">New Password</label>
              <input type="password" required minLength={8} className="input" value={passwords.new_password} onChange={(e) => setPasswords({ ...passwords, new_password: e.target.value })} />
            </div>
            <div>
              <label className="label">Confirm New Password</label>
              <input type="password" required minLength={8} className="input" value={passwords.confirm_password} onChange={(e) => setPasswords({ ...passwords, confirm_password: e.target.value })} />
            </div>
            <button type="submit" className="btn-primary">Update Password</button>
          </form>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card overflow-hidden">
          <div className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-900">Active Sessions</div>
          <div className="divide-y divide-slate-100">
            {sessions.map((s: any) => (
              <div key={s.id} className="flex items-center justify-between px-4 py-3 text-xs">
                <div>
                  <p className="font-medium text-slate-900">IP: {s.ip_address || 'Local'}</p>
                  <p className="text-slate-500">{formatDateTime(s.last_activity)}</p>
                </div>
                <button type="button" onClick={() => revokeSession(s.id)} className="btn-secondary text-xs py-1 px-2.5">
                  Revoke
                </button>
              </div>
            ))}
            {sessions.length === 0 && <p className="p-4 text-xs text-slate-400">No active sessions found.</p>}
          </div>
        </div>

        <div className="card overflow-hidden">
          <div className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-900">Login History</div>
          <div className="divide-y divide-slate-100 max-h-64 overflow-y-auto">
            {history.slice(0, 10).map((h: any) => (
              <div key={h.id} className="flex items-center justify-between px-4 py-2.5 text-xs">
                <div>
                  <p className="text-slate-900">{formatDateTime(h.created_at)}</p>
                  <p className="text-slate-500">{h.ip_address || 'Local'} {h.failure_reason && `• ${h.failure_reason}`}</p>
                </div>
                <StatusBadge status={h.success ? 'active' : 'failed'} />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
