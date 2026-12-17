import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Modal } from '@/components/ui/Modal'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatCurrency } from '@/utils/format'

export function ShippingPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({ order: '', carrier: 'BlueDart', weight_kg: '0.5', shipping_address: '' })

  const { data: shipments = [] } = useQuery({
    queryKey: ['shipments'],
    queryFn: async () => unpackList<any>((await api.get('/shipping/shipments/')).data),
  })
  const { data: methods = [] } = useQuery({
    queryKey: ['shipping-methods'],
    queryFn: async () => unpackList<any>((await api.get('/shipping/methods/')).data),
  })
  const { data: orders = [] } = useQuery({
    queryKey: ['orders-for-shipping'],
    queryFn: async () => unpackList<any>((await api.get('/orders/', { params: { page_size: 50 } })).data),
  })

  const createShipment = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/shipping/shipments/', { ...form, order: Number(form.order) })
      setOpen(false)
      qc.invalidateQueries({ queryKey: ['shipments'] })
      showToast('Shipment created.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const updateStatus = async (id: number, status: string) => {
    try {
      await api.post(`/shipping/shipments/${id}/update-status/`, { status, location: 'Hub', message: `Updated to ${status}` })
      qc.invalidateQueries({ queryKey: ['shipments'] })
      showToast(`Shipment marked ${status}.`)
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Shipping & Delivery"
        subtitle="Manage shipping carriers, dispatches, tracking numbers, and delivery confirmations."
        actions={
          <PermissionGate permission="shipping.manage">
            <button
              type="button"
              onClick={() => {
                setForm({ ...form, order: String(orders[0]?.id || ''), shipping_address: orders[0]?.shipping_address || '' })
                setOpen(true)
              }}
              className="btn-primary text-xs"
            >
              <Plus className="h-3.5 w-3.5" /> Create Shipment
            </button>
          </PermissionGate>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {methods.map((m: any) => (
          <div key={m.id} className="card p-4">
            <p className="text-sm font-semibold text-slate-900">{m.name}</p>
            <p className="text-xs text-slate-500">{m.carrier} • Est. {m.estimated_days} days</p>
            <p className="mt-2 text-sm font-semibold text-slate-900">{formatCurrency(m.cost)}</p>
          </div>
        ))}
      </div>

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Tracking #</th>
                <th className="px-4 py-3">Order #</th>
                <th className="px-4 py-3">Carrier</th>
                <th className="px-4 py-3">Weight</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {shipments.map((s: any) => (
                <tr key={s.id}>
                  <td className="px-4 py-3 font-mono font-medium">{s.tracking_number}</td>
                  <td className="px-4 py-3 font-mono">{s.order_number}</td>
                  <td className="px-4 py-3">{s.carrier}</td>
                  <td className="px-4 py-3">{s.weight_kg} kg</td>
                  <td className="px-4 py-3"><StatusBadge status={s.status} /></td>
                  <td className="px-4 py-3 text-right space-x-1">
                    <PermissionGate permission="shipping.manage">
                      {s.status === 'pending' && <button type="button" onClick={() => updateStatus(s.id, 'dispatched')} className="btn-primary text-[11px] py-1 px-2">Dispatch</button>}
                      {s.status === 'dispatched' && <button type="button" onClick={() => updateStatus(s.id, 'in_transit')} className="btn-secondary text-[11px] py-1 px-2">In Transit</button>}
                      {['dispatched', 'in_transit', 'out_for_delivery'].includes(s.status) && (
                        <button type="button" onClick={() => updateStatus(s.id, 'delivered')} className="btn-primary text-[11px] py-1 px-2">Delivered</button>
                      )}
                    </PermissionGate>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="Create Shipment">
        <form onSubmit={createShipment} className="space-y-3">
          <div>
            <label className="label">Order</label>
            <select className="input" required value={form.order} onChange={(e) => setForm({ ...form, order: e.target.value })}>
              {orders.map((o: any) => <option key={o.id} value={o.id}>{o.order_number} — {o.customer_name}</option>)}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div><label className="label">Carrier</label><input className="input" required value={form.carrier} onChange={(e) => setForm({ ...form, carrier: e.target.value })} /></div>
            <div><label className="label">Weight (kg)</label><input type="number" step="0.1" className="input" value={form.weight_kg} onChange={(e) => setForm({ ...form, weight_kg: e.target.value })} /></div>
          </div>
          <div><label className="label">Address</label><textarea className="input" rows={2} value={form.shipping_address} onChange={(e) => setForm({ ...form, shipping_address: e.target.value })} /></div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Create</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
