import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus, Trash2 } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Modal } from '@/components/ui/Modal'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatCurrency, formatDate } from '@/utils/format'

export function DiscountsPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState({
    code: '',
    name: '',
    discount_type: 'percentage',
    discount_value: '15',
    min_purchase: '500',
    valid_from: new Date().toISOString().slice(0, 16),
    valid_until: new Date(Date.now() + 30 * 86400000).toISOString().slice(0, 16),
  })
  const [testCode, setTestCode] = useState('')
  const [testAmount, setTestAmount] = useState('2000')
  const [testResult, setTestResult] = useState<any>(null)

  const { data: coupons = [] } = useQuery({
    queryKey: ['coupons'],
    queryFn: async () => unpackList<any>((await api.get('/discounts/coupons/')).data),
  })
  const { data: promotions = [] } = useQuery({
    queryKey: ['promotions'],
    queryFn: async () => unpackList<any>((await api.get('/discounts/promotions/')).data),
  })

  const createCoupon = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/discounts/coupons/', {
        ...form,
        code: form.code.toUpperCase(),
        valid_from: new Date(form.valid_from).toISOString(),
        valid_until: new Date(form.valid_until).toISOString(),
      })
      setOpen(false)
      qc.invalidateQueries({ queryKey: ['coupons'] })
      showToast('Coupon created.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const deleteCoupon = async (id: number) => {
    try {
      await api.delete(`/discounts/coupons/${id}/`)
      qc.invalidateQueries({ queryKey: ['coupons'] })
      showToast('Coupon deleted.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const validateCoupon = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const res = await api.post('/discounts/coupons/validate/', { code: testCode, order_amount: testAmount })
      setTestResult(res.data)
    } catch (err) {
      setTestResult({ valid: false, message: extractErrorMessage(err, 'Invalid coupon.') })
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Discounts & Offers"
        subtitle="Manage promotional campaigns, coupon codes, validity windows, and usage limits."
        actions={
          <PermissionGate permission="discounts.manage">
            <button type="button" onClick={() => setOpen(true)} className="btn-primary text-xs">
              <Plus className="h-3.5 w-3.5" /> Create Coupon
            </button>
          </PermissionGate>
        }
      />

      <form onSubmit={validateCoupon} className="card p-4 flex flex-col sm:flex-row gap-3 items-end">
        <div className="flex-1 w-full">
          <label className="label">Validate Coupon Code</label>
          <input className="input font-mono uppercase" placeholder="WELCOME10" value={testCode} onChange={(e) => setTestCode(e.target.value)} required />
        </div>
        <div className="sm:w-44 w-full">
          <label className="label">Order Amount (₹)</label>
          <input type="number" className="input" value={testAmount} onChange={(e) => setTestAmount(e.target.value)} required />
        </div>
        <button type="submit" className="btn-secondary text-xs w-full sm:w-auto">Test Coupon</button>
        {testResult && (
          <div className={`text-xs px-3 py-2 rounded border ${testResult.valid ? 'bg-emerald-50 border-emerald-200 text-emerald-800' : 'bg-red-50 border-red-200 text-red-800'}`}>
            {testResult.valid ? `Valid • Saves ${formatCurrency(testResult.discount_amount)}` : testResult.message}
          </div>
        )}
      </form>

      <div className="card overflow-hidden">
        <div className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-900">Active Coupons</div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Code</th>
                <th className="px-4 py-3">Name</th>
                <th className="px-4 py-3">Discount</th>
                <th className="px-4 py-3">Min Purchase</th>
                <th className="px-4 py-3">Used</th>
                <th className="px-4 py-3">Valid Until</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {coupons.map((c: any) => (
                <tr key={c.id}>
                  <td className="px-4 py-3 font-mono font-semibold text-slate-900">{c.code}</td>
                  <td className="px-4 py-3">{c.name}</td>
                  <td className="px-4 py-3">{c.discount_type === 'percentage' ? `${c.discount_value}%` : formatCurrency(c.discount_value)}</td>
                  <td className="px-4 py-3">{formatCurrency(c.min_purchase)}</td>
                  <td className="px-4 py-3">{c.used_count} / {c.usage_limit || '∞'}</td>
                  <td className="px-4 py-3 text-slate-500">{formatDate(c.valid_until)}</td>
                  <td className="px-4 py-3"><StatusBadge status={c.is_active ? 'active' : 'inactive'} /></td>
                  <td className="px-4 py-3 text-right">
                    <PermissionGate permission="discounts.manage">
                      <button type="button" onClick={() => deleteCoupon(c.id)} className="p-1.5 text-red-600 hover:bg-red-50 rounded"><Trash2 className="h-3.5 w-3.5" /></button>
                    </PermissionGate>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {promotions.map((pr: any) => (
          <div key={pr.id} className="card p-4">
            <div className="flex justify-between items-start">
              <div>
                <h3 className="text-sm font-semibold text-slate-900">{pr.name}</h3>
                <p className="text-xs text-slate-500 mt-0.5">{pr.description}</p>
              </div>
              <span className="rounded bg-slate-900 text-white px-2 py-0.5 text-xs font-medium">{pr.discount_percentage}% Off</span>
            </div>
            <p className="mt-2 text-[11px] text-slate-500">
              {pr.category_name || 'All categories'} • {formatDate(pr.start_date)} – {formatDate(pr.end_date)}
            </p>
          </div>
        ))}
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="Create Coupon">
        <form onSubmit={createCoupon} className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div><label className="label">Code</label><input className="input font-mono uppercase" required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} placeholder="SUMMER20" /></div>
            <div><label className="label">Name</label><input className="input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} /></div>
            <div>
              <label className="label">Type</label>
              <select className="input" value={form.discount_type} onChange={(e) => setForm({ ...form, discount_type: e.target.value })}>
                <option value="percentage">Percentage</option>
                <option value="fixed">Fixed Amount</option>
              </select>
            </div>
            <div><label className="label">Value</label><input type="number" step="0.01" className="input" required value={form.discount_value} onChange={(e) => setForm({ ...form, discount_value: e.target.value })} /></div>
            <div><label className="label">Min Purchase (₹)</label><input type="number" className="input" value={form.min_purchase} onChange={(e) => setForm({ ...form, min_purchase: e.target.value })} /></div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div><label className="label">Valid From</label><input type="datetime-local" className="input" required value={form.valid_from} onChange={(e) => setForm({ ...form, valid_from: e.target.value })} /></div>
            <div><label className="label">Valid Until</label><input type="datetime-local" className="input" required value={form.valid_until} onChange={(e) => setForm({ ...form, valid_until: e.target.value })} /></div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Create Coupon</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
