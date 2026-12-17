import React from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { CheckCheck, Check } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { EmptyState } from '@/components/ui/EmptyState'
import { useToast } from '@/context/ToastContext'
import { formatDateTime } from '@/utils/format'

export function NotificationsPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()

  const { data: notifications = [] } = useQuery({
    queryKey: ['notifications'],
    queryFn: async () => unpackList<any>((await api.get('/notifications/')).data),
  })

  const { data: prefs } = useQuery({
    queryKey: ['notification-prefs'],
    queryFn: async () => (await api.get('/notifications/preferences/')).data,
  })

  const markRead = async (id: number) => {
    await api.post(`/notifications/${id}/mark-read/`)
    qc.invalidateQueries({ queryKey: ['notifications'] })
    qc.invalidateQueries({ queryKey: ['notifications-unread'] })
  }

  const markAllRead = async () => {
    await api.post('/notifications/mark-all-read/')
    qc.invalidateQueries({ queryKey: ['notifications'] })
    qc.invalidateQueries({ queryKey: ['notifications-unread'] })
    showToast('All notifications marked as read.')
  }

  const togglePref = async (key: string, val: boolean) => {
    await api.patch('/notifications/preferences/', { [key]: val })
    qc.invalidateQueries({ queryKey: ['notification-prefs'] })
    showToast('Preference updated.')
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Notifications"
        subtitle="Stay updated on orders, inventory alerts, approvals, and refunds."
        actions={
          <button type="button" onClick={markAllRead} className="btn-secondary text-xs">
            <CheckCheck className="h-3.5 w-3.5" /> Mark All Read
          </button>
        }
      />

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2 card divide-y divide-slate-100">
          {notifications.length === 0 ? (
            <EmptyState title="No notifications" />
          ) : (
            notifications.map((n: any) => (
              <div key={n.id} className={`p-4 flex items-start justify-between gap-3 ${n.is_read ? '' : 'bg-slate-50'}`}>
                <div>
                  <p className="text-sm font-medium text-slate-900">{n.title}</p>
                  <p className="text-xs text-slate-600 mt-0.5">{n.message}</p>
                  <p className="text-[11px] text-slate-400 mt-1">{formatDateTime(n.created_at)}</p>
                </div>
                {!n.is_read && (
                  <button type="button" onClick={() => markRead(n.id)} className="btn-secondary text-[11px] py-1 px-2 shrink-0">
                    <Check className="h-3.5 w-3.5" /> Read
                  </button>
                )}
              </div>
            ))
          )}
        </div>

        <div className="card p-5 space-y-3 h-fit">
          <h2 className="text-sm font-semibold text-slate-900">Preferences</h2>
          {prefs && (
            <div className="space-y-2.5 text-xs">
              {[
                ['in_app_enabled', 'In-app notifications'],
                ['email_orders', 'Order email updates'],
                ['email_inventory_alerts', 'Low-stock email alerts'],
                ['email_promotions', 'Promotional updates'],
              ].map(([k, label]) => (
                <label key={k} className="flex items-center justify-between cursor-pointer">
                  <span className="text-slate-700">{label}</span>
                  <input
                    type="checkbox"
                    checked={Boolean(prefs[k])}
                    onChange={(e) => togglePref(k, e.target.checked)}
                    className="h-4 w-4 rounded border-slate-300 text-slate-900 focus:ring-slate-700"
                  />
                </label>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
