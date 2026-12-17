import React from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { EmptyState } from '@/components/ui/EmptyState'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatCurrency, formatDateTime } from '@/utils/format'

export function ReturnsPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()

  const { data: returns = [] } = useQuery({
    queryKey: ['returns'],
    queryFn: async () => unpackList<any>((await api.get('/returns/')).data),
  })

  const runAction = async (id: number, action: string, body?: object) => {
    try {
      await api.post(`/returns/${id}/${action}/`, body || {})
      showToast(`Return ${action.replace('-', ' ')} completed.`)
      qc.invalidateQueries({ queryKey: ['returns'] })
      qc.invalidateQueries({ queryKey: ['inventory'] })
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader title="Returns & Exchanges" subtitle="Approve requests, perform warehouse inspections, restock items, and process refunds." />

      <div className="card overflow-hidden">
        {returns.length === 0 ? (
          <EmptyState title="No return requests" description="Return requests submitted from delivered orders will appear here." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
                <tr>
                  <th className="px-4 py-3">Return #</th>
                  <th className="px-4 py-3">Order #</th>
                  <th className="px-4 py-3">Customer</th>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">Reason</th>
                  <th className="px-4 py-3">Amount</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {returns.map((r: any) => (
                  <tr key={r.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-mono font-medium">{r.return_number}</td>
                    <td className="px-4 py-3 font-mono">{r.order_number}</td>
                    <td className="px-4 py-3">{r.customer_name}</td>
                    <td className="px-4 py-3 capitalize">{r.return_type}</td>
                    <td className="px-4 py-3 text-slate-600">{r.reason}</td>
                    <td className="px-4 py-3 font-medium">{formatCurrency(r.refund_amount)}</td>
                    <td className="px-4 py-3"><StatusBadge status={r.status} /></td>
                    <td className="px-4 py-3 text-slate-500">{formatDateTime(r.created_at)}</td>
                    <td className="px-4 py-3 text-right space-x-1">
                      {r.status === 'requested' && (
                        <PermissionGate permission="returns.approve">
                          <button type="button" onClick={() => runAction(r.id, 'approve')} className="btn-primary text-[11px] py-1 px-2">Approve</button>
                          <button type="button" onClick={() => runAction(r.id, 'reject')} className="btn-secondary text-[11px] py-1 px-2">Reject</button>
                        </PermissionGate>
                      )}
                      {r.status === 'approved' && (
                        <PermissionGate permission="returns.inspect">
                          <button type="button" onClick={() => runAction(r.id, 'inspect', { restock: true })} className="btn-primary text-[11px] py-1 px-2">Inspect & Restock</button>
                        </PermissionGate>
                      )}
                      {r.status === 'refund_initiated' && (
                        <PermissionGate permission="payments.manage">
                          <button type="button" onClick={() => runAction(r.id, 'complete-refund')} className="btn-primary text-[11px] py-1 px-2">Complete Refund</button>
                        </PermissionGate>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
