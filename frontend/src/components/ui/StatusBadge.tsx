import React from 'react'

const STATUS_STYLES: Record<string, string> = {
  active: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  approved: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  delivered: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  received: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  completed: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  paid: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  pending: 'bg-amber-50 text-amber-700 border-amber-200',
  pending_approval: 'bg-amber-50 text-amber-700 border-amber-200',
  requested: 'bg-amber-50 text-amber-700 border-amber-200',
  draft: 'bg-slate-100 text-slate-700 border-slate-200',
  inactive: 'bg-slate-100 text-slate-600 border-slate-200',
  archived: 'bg-slate-100 text-slate-600 border-slate-200',
  closed: 'bg-slate-100 text-slate-600 border-slate-200',
  processing: 'bg-blue-50 text-blue-700 border-blue-200',
  confirmed: 'bg-blue-50 text-blue-700 border-blue-200',
  packed: 'bg-blue-50 text-blue-700 border-blue-200',
  shipped: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  dispatched: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  in_transit: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  partially_received: 'bg-sky-50 text-sky-700 border-sky-200',
  refund_initiated: 'bg-purple-50 text-purple-700 border-purple-200',
  refunded: 'bg-purple-50 text-purple-700 border-purple-200',
  exchange_processed: 'bg-cyan-50 text-cyan-700 border-cyan-200',
  cancelled: 'bg-red-50 text-red-700 border-red-200',
  rejected: 'bg-red-50 text-red-700 border-red-200',
  failed: 'bg-red-50 text-red-700 border-red-200',
  out_of_stock: 'bg-red-50 text-red-700 border-red-200',
  returned: 'bg-orange-50 text-orange-700 border-orange-200',
  vip: 'bg-amber-50 text-amber-800 border-amber-200',
  regular: 'bg-blue-50 text-blue-700 border-blue-200',
  new: 'bg-slate-100 text-slate-700 border-slate-200',
}

export function StatusBadge({ status }: { status: string | undefined | null }) {
  const key = (status || 'unknown').toLowerCase()
  const style = STATUS_STYLES[key] || 'bg-slate-100 text-slate-700 border-slate-200'
  return (
    <span className={`inline-flex items-center rounded border px-2 py-0.5 text-xs font-medium capitalize ${style}`}>
      {key.replace(/_/g, ' ')}
    </span>
  )
}
