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

export function SuppliersPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({ name: '', code: '', contact_person: '', email: '', phone: '', city: '', state: '', payment_terms: 'Net 30' })

  const { data: suppliers = [] } = useQuery({
    queryKey: ['suppliers'],
    queryFn: async () => unpackList<any>((await api.get('/suppliers/')).data),
  })

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/suppliers/', form)
      setOpen(false)
      setForm({ name: '', code: '', contact_person: '', email: '', phone: '', city: '', state: '', payment_terms: 'Net 30' })
      qc.invalidateQueries({ queryKey: ['suppliers'] })
      showToast('Supplier added.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Suppliers"
        subtitle="Manage textile vendors, contact details, payment terms, and ratings."
        actions={
          <PermissionGate permission="suppliers.manage">
            <button type="button" onClick={() => setOpen(true)} className="btn-primary text-xs">
              <Plus className="h-3.5 w-3.5" /> Add Supplier
            </button>
          </PermissionGate>
        }
      />

      <div className="card overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Supplier</th>
                <th className="px-4 py-3">Code</th>
                <th className="px-4 py-3">Contact</th>
                <th className="px-4 py-3">Location</th>
                <th className="px-4 py-3">Terms</th>
                <th className="px-4 py-3">Rating</th>
                <th className="px-4 py-3">POs</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {suppliers.map((s: any) => (
                <tr key={s.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-medium text-slate-900">{s.name}</td>
                  <td className="px-4 py-3 font-mono">{s.code}</td>
                  <td className="px-4 py-3">
                    <p>{s.contact_person || '—'}</p>
                    <p className="text-[11px] text-slate-500">{s.email}</p>
                  </td>
                  <td className="px-4 py-3 text-slate-600">{s.city}, {s.state}</td>
                  <td className="px-4 py-3">{s.payment_terms}</td>
                  <td className="px-4 py-3 font-medium">{s.rating} / 5</td>
                  <td className="px-4 py-3">{s.purchase_order_count || 0}</td>
                  <td className="px-4 py-3"><StatusBadge status={s.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="Add Supplier">
        <form onSubmit={handleCreate} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div><label className="label">Name</label><input className="input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
            <div><label className="label">Code</label><input className="input font-mono" required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} placeholder="SUP-003" /></div>
            <div><label className="label">Contact Person</label><input className="input" value={form.contact_person} onChange={(e) => setForm({ ...form, contact_person: e.target.value })} /></div>
            <div><label className="label">Email</label><input type="email" className="input" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} /></div>
            <div><label className="label">Phone</label><input className="input" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} /></div>
            <div><label className="label">Payment Terms</label><input className="input" value={form.payment_terms} onChange={(e) => setForm({ ...form, payment_terms: e.target.value })} /></div>
            <div><label className="label">City</label><input className="input" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} /></div>
            <div><label className="label">State</label><input className="input" value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value })} /></div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Create Supplier</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
