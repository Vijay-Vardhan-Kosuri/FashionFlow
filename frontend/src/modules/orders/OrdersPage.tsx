import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Eye, Search } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Modal } from '@/components/ui/Modal'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { LoadingState, EmptyState } from '@/components/ui/EmptyState'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatCurrency, formatDateTime } from '@/utils/format'

export function OrdersPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [selected, setSelected] = useState<any | null>(null)
  const [returnReason, setReturnReason] = useState('')

  const { data: orders = [], isLoading } = useQuery({
    queryKey: ['orders', search, statusFilter],
    queryFn: async () =>
      unpackList<any>(
        (await api.get('/orders/', { params: { search: search || undefined, status: statusFilter || undefined, page_size: 100 } })).data
      ),
  })

  const runAction = async (id: number, action: string) => {
    try {
      const res = await api.post(`/orders/${id}/${action}/`)
      showToast(`Order updated to ${res.data.status}.`)
      qc.invalidateQueries({ queryKey: ['orders'] })
      if (selected?.id === id) setSelected(res.data)
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const requestReturn = async (order: any) => {
    try {
      await api.post('/returns/', {
        order: order.id,
        return_type: 'refund',
        reason: returnReason || 'Size / fit issue',
        items: order.items?.map((i: any) => ({ order_item: i.id, quantity: i.quantity })) || [],
      })
      showToast('Return request submitted.')
      setReturnReason('')
      setSelected(null)
      qc.invalidateQueries({ queryKey: ['returns'] })
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader title="Orders" subtitle="Track customer orders, confirm fulfillment, dispatch shipments, and handle returns." />

      <div className="card p-3 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="h-4 w-4 text-slate-400 absolute left-3 top-2.5" />
          <input className="input pl-9" placeholder="Search order number, customer name, or email..." value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
        <select className="input sm:w-44" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="confirmed">Confirmed</option>
          <option value="processing">Processing</option>
          <option value="packed">Packed</option>
          <option value="shipped">Shipped</option>
          <option value="delivered">Delivered</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      <div className="card overflow-hidden">
        {isLoading ? (
          <LoadingState />
        ) : orders.length === 0 ? (
          <EmptyState title="No orders found" />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
                <tr>
                  <th className="px-4 py-3">Order #</th>
                  <th className="px-4 py-3">Customer</th>
                  <th className="px-4 py-3">Items</th>
                  <th className="px-4 py-3">Total</th>
                  <th className="px-4 py-3">Payment</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {orders.map((o: any) => (
                  <tr key={o.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-mono font-medium">{o.order_number}</td>
                    <td className="px-4 py-3">
                      <p className="font-medium text-slate-900">{o.customer_name}</p>
                      <p className="text-[11px] text-slate-500">{o.customer_email}</p>
                    </td>
                    <td className="px-4 py-3">{o.items?.length || 0}</td>
                    <td className="px-4 py-3 font-semibold tabular-nums">{formatCurrency(o.total_amount)}</td>
                    <td className="px-4 py-3"><StatusBadge status={o.payment_status} /></td>
                    <td className="px-4 py-3"><StatusBadge status={o.status} /></td>
                    <td className="px-4 py-3 text-slate-500">{formatDateTime(o.created_at)}</td>
                    <td className="px-4 py-3 text-right">
                      <button type="button" onClick={() => setSelected(o)} className="btn-secondary text-[11px] py-1 px-2">
                        <Eye className="h-3.5 w-3.5" /> View
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      <Modal open={Boolean(selected)} onClose={() => setSelected(null)} title={`Order ${selected?.order_number || ''}`} size="lg">
        {selected && (
          <div className="space-y-4 text-xs">
            <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-200">
              <div className="flex items-center gap-2">
                <StatusBadge status={selected.status} />
                <StatusBadge status={selected.payment_status} />
              </div>
              <div className="flex flex-wrap gap-1.5">
                <PermissionGate permission="orders.process">
                  {selected.status === 'pending' && <button type="button" onClick={() => runAction(selected.id, 'confirm')} className="btn-primary text-[11px] py-1 px-2.5">Confirm</button>}
                  {selected.status === 'confirmed' && <button type="button" onClick={() => runAction(selected.id, 'process')} className="btn-primary text-[11px] py-1 px-2.5">Process</button>}
                  {selected.status === 'processing' && <button type="button" onClick={() => runAction(selected.id, 'pack')} className="btn-primary text-[11px] py-1 px-2.5">Pack</button>}
                  {selected.status === 'packed' && <button type="button" onClick={() => runAction(selected.id, 'ship')} className="btn-primary text-[11px] py-1 px-2.5">Ship</button>}
                  {selected.status === 'shipped' && <button type="button" onClick={() => runAction(selected.id, 'deliver')} className="btn-primary text-[11px] py-1 px-2.5">Mark Delivered</button>}
                </PermissionGate>
                {!['delivered', 'cancelled', 'returned'].includes(selected.status) && (
                  <button type="button" onClick={() => runAction(selected.id, 'cancel')} className="btn-danger text-[11px] py-1 px-2.5">Cancel Order</button>
                )}
              </div>
            </div>

            <div className="border border-slate-200 rounded-md overflow-hidden">
              <table className="w-full text-left">
                <thead className="bg-slate-50 border-b border-slate-200">
                  <tr>
                    <th className="px-3 py-2">Item</th>
                    <th className="px-3 py-2">SKU</th>
                    <th className="px-3 py-2">Qty</th>
                    <th className="px-3 py-2 text-right">Total</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {selected.items?.map((i: any) => (
                    <tr key={i.id}>
                      <td className="px-3 py-2">{i.product_name} ({i.size_name}/{i.color_name})</td>
                      <td className="px-3 py-2 font-mono">{i.sku}</td>
                      <td className="px-3 py-2">{i.quantity}</td>
                      <td className="px-3 py-2 text-right font-medium">{formatCurrency(i.line_total)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="grid sm:grid-cols-2 gap-4">
              <div>
                <p className="font-semibold text-slate-900 mb-1">Shipping Address</p>
                <p className="text-slate-600">{selected.shipping_address || '—'}</p>
              </div>
              <div className="space-y-1 text-right">
                <p>Subtotal: {formatCurrency(selected.subtotal)}</p>
                <p>Discount: -{formatCurrency(selected.discount_amount)}</p>
                <p>Tax: {formatCurrency(selected.tax_amount)}</p>
                <p className="font-semibold text-sm text-slate-900">Total: {formatCurrency(selected.total_amount)}</p>
              </div>
            </div>

            {selected.status === 'delivered' && (
              <div className="border-t border-slate-200 pt-3 flex gap-2">
                <input className="input" placeholder="Return reason (e.g. Size too small)" value={returnReason} onChange={(e) => setReturnReason(e.target.value)} />
                <button type="button" onClick={() => requestReturn(selected)} className="btn-secondary text-xs shrink-0">Request Return</button>
              </div>
            )}
          </div>
        )}
      </Modal>
    </div>
  )
}
