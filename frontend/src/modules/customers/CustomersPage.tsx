import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus, Award } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Modal } from '@/components/ui/Modal'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatCurrency } from '@/utils/format'

export function CustomersPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({ full_name: '', email: '', phone: '', segment: 'new' })

  const { data: customers = [] } = useQuery({
    queryKey: ['customers'],
    queryFn: async () => unpackList<any>((await api.get('/customers/')).data),
  })

  const createCustomer = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/customers/', form)
      setOpen(false)
      setForm({ full_name: '', email: '', phone: '', segment: 'new' })
      qc.invalidateQueries({ queryKey: ['customers'] })
      showToast('Customer added.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const addPoints = async (id: number) => {
    try {
      await api.post(`/customers/${id}/adjust-points/`, { points: 50, reason: 'Loyalty bonus' })
      qc.invalidateQueries({ queryKey: ['customers'] })
      showToast('Added 50 loyalty points.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Customers"
        subtitle="Manage customer profiles, segmentation, order frequency, and loyalty points."
        actions={
          <PermissionGate permission="customers.manage">
            <button type="button" onClick={() => setOpen(true)} className="btn-primary text-xs">
              <Plus className="h-3.5 w-3.5" /> Add Customer
            </button>
          </PermissionGate>
        }
      />

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Customer</th>
                <th className="px-4 py-3">Phone</th>
                <th className="px-4 py-3">Segment</th>
                <th className="px-4 py-3">Orders</th>
                <th className="px-4 py-3">Total Spent</th>
                <th className="px-4 py-3">Loyalty Points</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {customers.map((c: any) => (
                <tr key={c.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3">
                    <p className="font-medium text-slate-900">{c.full_name}</p>
                    <p className="text-[11px] text-slate-500">{c.email}</p>
                  </td>
                  <td className="px-4 py-3">{c.phone || '—'}</td>
                  <td className="px-4 py-3"><StatusBadge status={c.segment} /></td>
                  <td className="px-4 py-3 tabular-nums">{c.total_orders}</td>
                  <td className="px-4 py-3 font-semibold tabular-nums">{formatCurrency(c.total_spent)}</td>
                  <td className="px-4 py-3 font-medium tabular-nums">{c.loyalty_points} pts</td>
                  <td className="px-4 py-3 text-right">
                    <PermissionGate permission="customers.manage">
                      <button type="button" onClick={() => addPoints(c.id)} className="btn-secondary text-[11px] py-1 px-2">
                        <Award className="h-3.5 w-3.5" /> +50 pts
                      </button>
                    </PermissionGate>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="Add Customer">
        <form onSubmit={createCustomer} className="space-y-3">
          <div><label className="label">Full Name</label><input className="input" required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} /></div>
          <div><label className="label">Email</label><input type="email" className="input" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /></div>
          <div><label className="label">Phone</label><input className="input" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></div>
          <div>
            <label className="label">Segment</label>
            <select className="input" value={form.segment} onChange={(e) => setForm({ ...form, segment: e.target.value })}>
              <option value="new">New</option>
              <option value="regular">Regular</option>
              <option value="vip">VIP</option>
              <option value="wholesale">Wholesale</option>
            </select>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Create</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
