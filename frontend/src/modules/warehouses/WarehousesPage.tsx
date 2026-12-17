import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Modal } from '@/components/ui/Modal'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage } from '@/utils/format'

export function WarehousesPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({ name: '', code: '', city: '', state: '', address: '', capacity_units: '25000' })

  const { data: warehouses = [] } = useQuery({
    queryKey: ['warehouses'],
    queryFn: async () => unpackList<any>((await api.get('/warehouses/')).data),
  })

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/warehouses/', { ...form, capacity_units: Number(form.capacity_units) })
      setOpen(false)
      setForm({ name: '', code: '', city: '', state: '', address: '', capacity_units: '25000' })
      qc.invalidateQueries({ queryKey: ['warehouses'] })
      showToast('Warehouse created.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Warehouses"
        subtitle="Manage fulfillment centers, capacity utilization, and locations."
        actions={
          <PermissionGate permission="warehouses.manage">
            <button type="button" onClick={() => setOpen(true)} className="btn-primary text-xs">
              <Plus className="h-3.5 w-3.5" /> Add Warehouse
            </button>
          </PermissionGate>
        }
      />

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {warehouses.map((w: any) => (
          <div key={w.id} className="card p-5 space-y-3">
            <div className="flex items-start justify-between">
              <div>
                <h3 className="text-sm font-semibold text-slate-900">{w.name}</h3>
                <p className="text-xs font-mono text-slate-500">{w.code} • {w.city}, {w.state}</p>
              </div>
              <StatusBadge status={w.is_active ? 'active' : 'inactive'} />
            </div>
            <div>
              <div className="flex justify-between text-xs mb-1">
                <span className="text-slate-500">Capacity Utilization</span>
                <span className="font-medium text-slate-900">{w.utilization_percent}%</span>
              </div>
              <div className="h-2 rounded-full bg-slate-100 overflow-hidden">
                <div className="h-full rounded-full bg-slate-800" style={{ width: `${Math.min(100, w.utilization_percent)}%` }} />
              </div>
              <p className="mt-1 text-[11px] text-slate-500">
                {Number(w.total_units || 0).toLocaleString()} / {Number(w.capacity_units || 0).toLocaleString()} units
              </p>
            </div>
            <p className="text-xs text-slate-600">{w.manager_email || 'No manager assigned'}</p>
          </div>
        ))}
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="Add Warehouse">
        <form onSubmit={handleCreate} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div><label className="label">Name</label><input className="input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
            <div><label className="label">Code</label><input className="input font-mono" required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} placeholder="WH-DEL-01" /></div>
            <div><label className="label">City</label><input className="input" required value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} /></div>
            <div><label className="label">State</label><input className="input" required value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} /></div>
          </div>
          <div><label className="label">Capacity (Units)</label><input type="number" className="input" required value={form.capacity_units} onChange={(e) => setForm({ ...form, capacity_units: e.target.value })} /></div>
          <div><label className="label">Address</label><textarea className="input" rows={2} value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} /></div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Create</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
