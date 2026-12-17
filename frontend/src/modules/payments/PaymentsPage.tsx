import React from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { CheckCircle2 } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { StatCard } from '@/components/ui/StatCard'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatCurrency, formatDateTime } from '@/utils/format'

export function PaymentsPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()

  const { data: summary } = useQuery({
    queryKey: ['finance-summary'],
    queryFn: async () => (await api.get('/payments/summary/')).data,
    retry: false,
  })
  const { data: payments = [] } = useQuery({
    queryKey: ['payments'],
    queryFn: async () => unpackList<any>((await api.get('/payments/')).data),
  })
  const { data: invoices = [] } = useQuery({
    queryKey: ['invoices'],
    queryFn: async () => unpackList<any>((await api.get('/payments/invoices/')).data),
  })

  const reconcile = async (id: number) => {
    try {
      await api.post(`/payments/${id}/reconcile/`)
      qc.invalidateQueries({ queryKey: ['payments'] })
      showToast('Payment reconciled.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader title="Payments & Finance" subtitle="Track revenue, reconciliations, refunds, and generated customer invoices." />

      {summary && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard label="Revenue" value={formatCurrency(summary.revenue)} />
          <StatCard label="Expenses" value={formatCurrency(summary.expenses)} />
          <StatCard label="Refunds" value={formatCurrency(summary.refunds)} />
          <StatCard label="Net Profit" value={formatCurrency(summary.net_profit)} />
        </div>
      )}

      <div className="card overflow-hidden">
        <div className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-900">Payment Transactions</div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Reference</th>
                <th className="px-4 py-3">Order #</th>
                <th className="px-4 py-3">Customer</th>
                <th className="px-4 py-3">Method</th>
                <th className="px-4 py-3">Amount</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3">Reconciled</th>
                <th className="px-4 py-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {payments.map((p: any) => (
                <tr key={p.id}>
                  <td className="px-4 py-3 font-mono">{p.reference_id}</td>
                  <td className="px-4 py-3 font-mono">{p.order_number}</td>
                  <td className="px-4 py-3">{p.customer_name}</td>
                  <td className="px-4 py-3 uppercase">{p.method}</td>
                  <td className="px-4 py-3 font-semibold">{formatCurrency(p.amount)}</td>
                  <td className="px-4 py-3"><StatusBadge status={p.status} /></td>
                  <td className="px-4 py-3">{p.reconciled ? <span className="text-emerald-700 font-medium">Yes</span> : 'No'}</td>
                  <td className="px-4 py-3 text-right">
                    {!p.reconciled && (
                      <PermissionGate permission="payments.manage">
                        <button type="button" onClick={() => reconcile(p.id)} className="btn-secondary text-[11px] py-1 px-2">
                          <CheckCircle2 className="h-3.5 w-3.5" /> Reconcile
                        </button>
                      </PermissionGate>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="card overflow-hidden">
        <div className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-900">Invoices</div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
              <tr>
                <th className="px-4 py-3">Invoice #</th>
                <th className="px-4 py-3">Order #</th>
                <th className="px-4 py-3">Customer</th>
                <th className="px-4 py-3">Subtotal</th>
                <th className="px-4 py-3">Tax</th>
                <th className="px-4 py-3">Total</th>
                <th className="px-4 py-3">Issued</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {invoices.map((inv: any) => (
                <tr key={inv.id}>
                  <td className="px-4 py-2.5 font-mono font-medium">{inv.invoice_number}</td>
                  <td className="px-4 py-2.5 font-mono">{inv.order_number}</td>
                  <td className="px-4 py-2.5">{inv.customer_name}</td>
                  <td className="px-4 py-2.5">{formatCurrency(inv.subtotal)}</td>
                  <td className="px-4 py-2.5">{formatCurrency(inv.tax_amount)}</td>
                  <td className="px-4 py-2.5 font-semibold">{formatCurrency(inv.total_amount)}</td>
                  <td className="px-4 py-2.5 text-slate-500">{formatDateTime(inv.issued_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
