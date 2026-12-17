import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Save } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage } from '@/utils/format'

export function SettingsPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [editing, setEditing] = useState<Record<number, string>>({})

  const { data: settings = [] } = useQuery({
    queryKey: ['app-settings'],
    queryFn: async () => unpackList<any>((await api.get('/accounts/settings/')).data),
  })

  const saveSetting = async (s: any) => {
    try {
      const parsed = editing[s.id] !== undefined ? JSON.parse(editing[s.id]) : s.value
      await api.patch(`/accounts/settings/${s.id}/`, { value: parsed })
      qc.invalidateQueries({ queryKey: ['app-settings'] })
      showToast(`Saved ${s.key}.`)
    } catch (err) {
      showToast(extractErrorMessage(err, 'Invalid JSON value.'), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader title="Application Settings" subtitle="Configure system-wide company, finance, and security settings." />

      <div className="card divide-y divide-slate-100">
        {settings.map((s: any) => (
          <div key={s.id} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="min-w-0">
              <p className="font-mono text-xs font-semibold text-slate-900">{s.key}</p>
              <p className="text-[11px] text-slate-500">{s.description} • <span className="capitalize">{s.category}</span></p>
            </div>
            <div className="flex items-center gap-2">
              <input
                className="input font-mono text-xs sm:w-64"
                value={editing[s.id] !== undefined ? editing[s.id] : JSON.stringify(s.value)}
                onChange={(e) => setEditing({ ...editing, [s.id]: e.target.value })}
              />
              <button type="button" onClick={() => saveSetting(s)} className="btn-primary text-xs shrink-0">
                <Save className="h-3.5 w-3.5" /> Save
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
