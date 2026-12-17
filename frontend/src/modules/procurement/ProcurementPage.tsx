import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Modal } from '@/components/ui/Modal'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatCurrency, formatDate } from '@/utils/format'

export function ProcurementPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({ supplier: '', warehouse: '', variant: '', ordered_qty: '25', unit_cost: '650', notes: '' })

  const { data: orders = [] } = useQuery({
    queryKey: ['purchase-orders'],
    queryFn: async () => unpackList<any>((await api.get('/procurement/purchase-orders/')).data),
  })
  const { data: suppliers = [] } = useQuery({
    queryKey: ['suppliers'],
    queryFn: async () => unpackList<any>((await api.get('/suppliers/')).data),
  })
  const { data: warehouses = [] } = useQuery({
    queryKey: ['warehouses'],
    queryFn: async () => unpackList<any>((await api.get('/warehouses/')).data),
  })
  const { data: variants = [] } = useQuery({
    queryKey: ['variants-all'],
    queryFn: async () => unpackList<any>((await api.get('/products/variants/', { params: { page_size: 200 } })).data),
  })

  const runAction = async (id: number, action: 'submit' | 'approve' | 'reject' | 'receive' | 'cancel') => {
    try {
      await api.post(`/procurement/purchase-orders/${id}/${action}/`)
      showToast(`PO ${action} completed.`)
      qc.invalidateQueries({ queryKey: ['purchase-orders'] })
      qc.invalidateQueries({ queryKey: ['inventory'] })
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/procurement/purchase-orders/', {
        supplier: Number(form.supplier),
        warehouse: Number(form.warehouse),
        notes: form.notes,
        items: [{ variant: Number(form.variant), ordered_qty: Number(form.ordered_qty), unit_cost: form.unit_cost }],
      })
      showToast('Purchase order created.')
      setOpen(false)
      qc.invalidateQueries({ queryKey: ['purchase-orders'] })
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Purchase Orders"
        subtitle="Create supplier POs, approve procurement, and confirm stock receipts."
        actions={
          <PermissionGate permission="procurement.create">
            <button
              type="button"
              onClick={() => {
                setForm({
                  ...form,
                  supplier: String(suppliers[0]?.id || ''),
                  warehouse: String(warehouses[0]?.id || ''),
                  variant: String(variants[0]?.id || ''),
                })
                setOpen(true)
              }}
              className="btn-primary text-xs"
            >
              <Plus className="h-3.5 w-3.5" /> New Purchase Order
            </button>
          </PermissionGate>
        }
      />

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">PO #</th>
                <th className="px-4 py-3">Supplier</th>
                <th className="px-4 py-3">Warehouse</th>
                <th className="px-4 py-3">Items</th>
                <th className="px-4 py-3">Total</th>
                <th className="px-4 py-3">Expected</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {orders.map((po: any) => (
                <tr key={po.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-mono font-medium">{po.po_number}</td>
                  <td className="px-4 py-3">{po.supplier_name}</td>
                  <td className="px-4 py-3">{po.warehouse_name}</td>
                  <td className="px-4 py-3">{po.items?.length || 0}</td>
                  <td className="px-4 py-3 font-semibold tabular-nums">{formatCurrency(po.total_amount)}</td>
                  <td className="px-4 py-3 text-slate-500">{formatDate(po.expected_delivery)}</td>
                  <td className="px-4 py-3"><StatusBadge status={po.status} /></td>
                  <td className="px-4 py-3 text-right space-x-1">
                    {po.status === 'draft' && (
                      <button type="button" onClick={() => runAction(po.id, 'submit')} className="btn-secondary text-[11px] py-1 px-2">Submit</button>
                    )}
                    {(po.status === 'draft' || po.status === 'pending_approval') && (
                      <PermissionGate permission="procurement.approve">
                        <button type="button" onClick={() => runAction(po.id, 'approve')} className="btn-primary text-[11px] py-1 px-2">Approve</button>
                        <button type="button" onClick={() => runAction(po.id, 'reject')} className="btn-secondary text-[11px] py-1 px-2">Reject</button>
                      </PermissionGate>
                    )}
                    {(po.status === 'approved' || po.status === 'ordered' || po.status === 'partially_received') && (
                      <PermissionGate permission="procurement.receive">
                        <button type="button" onClick={() => runAction(po.id, 'receive')} className="btn-primary text-[11px] py-1 px-2">Receive Stock</button>
                      </PermissionGate>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="Create Purchase Order">
        <form onSubmit={handleCreate} className="space-y-3">
          <div>
            <label className="label">Supplier</label>
            <select className="input" required value={form.supplier} onChange={(e) => setForm({ ...form, supplier: e.target.value })}>
              {suppliers.map((s: any) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Destination Warehouse</label>
            <select className="input" required value={form.warehouse} onChange={(e) => setForm({ ...form, warehouse: e.target.value })}>
              {warehouses.map((w: any) => <option key={w.id} value={w.id}>{w.name}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Product Variant</label>
            <select className="input" required value={form.variant} onChange={(e) => setForm({ ...form, variant: e.target.value })}>
              {variants.map((v: any) => <option key={v.id} value={v.id}>{v.sku} — {v.product_name}</option>)}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div><label className="label">Order Quantity</label><input type="number" min="1" className="input" required value={form.ordered_qty} onChange={(e) => setForm({ ...form, ordered_qty: e.target.value })} /></div>
            <div><label className="label">Unit Cost (₹)</label><input type="number" step="0.01" className="input" required value={form.unit_cost} onChange={(e) => setForm({ ...form, unit_cost: e.target.value })} /></div>
          </div>
          <div><label className="label">Notes</label><input className="input" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} /></div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Create PO</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
