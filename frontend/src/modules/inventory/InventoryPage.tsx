import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { ArrowLeftRight, SlidersHorizontal, Search } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { Modal } from '@/components/ui/Modal'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { LoadingState } from '@/components/ui/EmptyState'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatDateTime } from '@/utils/format'

export function InventoryPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [tab, setTab] = useState<'stock' | 'transfers' | 'movements'>('stock')
  const [search, setSearch] = useState('')
  const [adjustOpen, setAdjustOpen] = useState(false)
  const [transferOpen, setTransferOpen] = useState(false)
  const [adjForm, setAdjForm] = useState({ warehouse: '', variant: '', quantity_delta: '10', movement_type: 'adjustment', notes: '' })
  const [trfForm, setTrfForm] = useState({ source_warehouse: '', destination_warehouse: '', variant: '', quantity: '5', notes: '' })

  const { data: stock = [], isLoading } = useQuery({
    queryKey: ['inventory', search],
    queryFn: async () => unpackList<any>((await api.get('/inventory/', { params: { search: search || undefined, page_size: 100 } })).data),
  })
  const { data: transfers = [] } = useQuery({
    queryKey: ['stock-transfers'],
    queryFn: async () => unpackList<any>((await api.get('/inventory/transfers/')).data),
  })
  const { data: movements = [] } = useQuery({
    queryKey: ['inventory-movements'],
    queryFn: async () => unpackList<any>((await api.get('/inventory/movements/', { params: { page_size: 50 } })).data),
  })
  const { data: warehouses = [] } = useQuery({
    queryKey: ['warehouses'],
    queryFn: async () => unpackList<any>((await api.get('/warehouses/')).data),
  })
  const { data: variants = [] } = useQuery({
    queryKey: ['variants-all'],
    queryFn: async () => unpackList<any>((await api.get('/products/variants/', { params: { page_size: 200 } })).data),
  })

  const refreshAll = () => {
    qc.invalidateQueries({ queryKey: ['inventory'] })
    qc.invalidateQueries({ queryKey: ['stock-transfers'] })
    qc.invalidateQueries({ queryKey: ['inventory-movements'] })
    qc.invalidateQueries({ queryKey: ['dashboard-overview'] })
  }

  const handleAdjust = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/inventory/adjust/', {
        warehouse: Number(adjForm.warehouse),
        variant: Number(adjForm.variant),
        quantity_delta: Number(adjForm.quantity_delta),
        movement_type: adjForm.movement_type,
        notes: adjForm.notes,
      })
      showToast('Stock adjusted.')
      setAdjustOpen(false)
      refreshAll()
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const handleTransfer = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/inventory/transfers/', {
        source_warehouse: Number(trfForm.source_warehouse),
        destination_warehouse: Number(trfForm.destination_warehouse),
        variant: Number(trfForm.variant),
        quantity: Number(trfForm.quantity),
        notes: trfForm.notes,
      })
      showToast('Transfer requested.')
      setTransferOpen(false)
      refreshAll()
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const transferAction = async (id: number, action: 'approve' | 'reject' | 'dispatch' | 'receive' | 'cancel') => {
    try {
      await api.post(`/inventory/transfers/${id}/${action}/`)
      showToast(`Transfer ${action} completed.`)
      refreshAll()
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Inventory Management"
        subtitle="Track variant-level stock across warehouses, adjust quantities, and execute transfers."
        actions={
          <>
            <PermissionGate permission="inventory.adjust">
              <button
                type="button"
                onClick={() => {
                  setAdjForm({ ...adjForm, warehouse: String(warehouses[0]?.id || ''), variant: String(variants[0]?.id || '') })
                  setAdjustOpen(true)
                }}
                className="btn-secondary text-xs"
              >
                <SlidersHorizontal className="h-3.5 w-3.5" /> Adjust Stock
              </button>
            </PermissionGate>
            <PermissionGate permission="inventory.transfer">
              <button
                type="button"
                onClick={() => {
                  setTrfForm({
                    ...trfForm,
                    source_warehouse: String(warehouses[0]?.id || ''),
                    destination_warehouse: String(warehouses[1]?.id || warehouses[0]?.id || ''),
                    variant: String(variants[0]?.id || ''),
                  })
                  setTransferOpen(true)
                }}
                className="btn-primary text-xs"
              >
                <ArrowLeftRight className="h-3.5 w-3.5" /> New Transfer
              </button>
            </PermissionGate>
          </>
        }
      />

      <div className="flex items-center gap-2 border-b border-slate-200">
        {(['stock', 'transfers', 'movements'] as const).map((t) => (
          <button
            key={t}
            type="button"
            onClick={() => setTab(t)}
            className={`px-3 py-2 text-xs font-medium border-b-2 capitalize ${
              tab === t ? 'border-slate-900 text-slate-900' : 'border-transparent text-slate-500 hover:text-slate-700'
            }`}
          >
            {t === 'stock' ? 'Stock Levels' : t === 'transfers' ? `Transfers (${transfers.length})` : 'Movement History'}
          </button>
        ))}
      </div>

      {tab === 'stock' && (
        <div className="space-y-3">
          <div className="card p-3">
            <div className="relative">
              <Search className="h-4 w-4 text-slate-400 absolute left-3 top-2.5" />
              <input className="input pl-9" placeholder="Search SKU, product, warehouse, or bin..." value={search} onChange={(e) => setSearch(e.target.value)} />
            </div>
          </div>
          <div className="card overflow-hidden">
            {isLoading ? <LoadingState /> : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
                    <tr>
                      <th className="px-4 py-3">Warehouse</th>
                      <th className="px-4 py-3">SKU</th>
                      <th className="px-4 py-3">Product</th>
                      <th className="px-4 py-3">Size / Color</th>
                      <th className="px-4 py-3">On Hand</th>
                      <th className="px-4 py-3">Available</th>
                      <th className="px-4 py-3">Reorder</th>
                      <th className="px-4 py-3">Bin</th>
                      <th className="px-4 py-3">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {stock.map((i: any) => (
                      <tr key={i.id} className="hover:bg-slate-50">
                        <td className="px-4 py-2.5 font-medium text-slate-900">{i.warehouse_code}</td>
                        <td className="px-4 py-2.5 font-mono text-slate-700">{i.variant_sku}</td>
                        <td className="px-4 py-2.5 text-slate-900">{i.product_name}</td>
                        <td className="px-4 py-2.5 text-slate-600">{i.size_name} / {i.color_name}</td>
                        <td className="px-4 py-2.5 font-semibold tabular-nums">{i.quantity_on_hand}</td>
                        <td className="px-4 py-2.5 tabular-nums">{i.quantity_available}</td>
                        <td className="px-4 py-2.5 tabular-nums text-slate-500">{i.reorder_level}</td>
                        <td className="px-4 py-2.5 font-mono text-slate-500">{i.bin_location || '—'}</td>
                        <td className="px-4 py-2.5">
                          <StatusBadge status={i.is_out_of_stock ? 'out_of_stock' : i.is_low_stock ? 'pending' : 'active'} />
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}

      {tab === 'transfers' && (
        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
                <tr>
                  <th className="px-4 py-3">Transfer #</th>
                  <th className="px-4 py-3">From</th>
                  <th className="px-4 py-3">To</th>
                  <th className="px-4 py-3">Variant</th>
                  <th className="px-4 py-3">Qty</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {transfers.map((t: any) => (
                  <tr key={t.id} className="hover:bg-slate-50">
                    <td className="px-4 py-2.5 font-mono font-medium">{t.transfer_number}</td>
                    <td className="px-4 py-2.5">{t.source_warehouse_name}</td>
                    <td className="px-4 py-2.5">{t.destination_warehouse_name}</td>
                    <td className="px-4 py-2.5 font-mono">{t.variant_sku}</td>
                    <td className="px-4 py-2.5 font-semibold">{t.quantity}</td>
                    <td className="px-4 py-2.5"><StatusBadge status={t.status} /></td>
                    <td className="px-4 py-2.5 text-right space-x-1">
                      {t.status === 'pending' && (
                        <>
                          <button type="button" onClick={() => transferAction(t.id, 'approve')} className="btn-primary text-[11px] py-1 px-2">Approve</button>
                          <button type="button" onClick={() => transferAction(t.id, 'reject')} className="btn-secondary text-[11px] py-1 px-2">Reject</button>
                        </>
                      )}
                      {t.status === 'approved' && (
                        <button type="button" onClick={() => transferAction(t.id, 'dispatch')} className="btn-primary text-[11px] py-1 px-2">Dispatch</button>
                      )}
                      {t.status === 'dispatched' && (
                        <button type="button" onClick={() => transferAction(t.id, 'receive')} className="btn-primary text-[11px] py-1 px-2">Confirm Receipt</button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === 'movements' && (
        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase">
                <tr>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3">Warehouse</th>
                  <th className="px-4 py-3">SKU</th>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">Delta</th>
                  <th className="px-4 py-3">Before → After</th>
                  <th className="px-4 py-3">Notes</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {movements.map((m: any) => (
                  <tr key={m.id}>
                    <td className="px-4 py-2.5 text-slate-500">{formatDateTime(m.created_at)}</td>
                    <td className="px-4 py-2.5 font-medium">{m.warehouse_code}</td>
                    <td className="px-4 py-2.5 font-mono">{m.variant_sku}</td>
                    <td className="px-4 py-2.5 capitalize">{m.movement_type.replace('_', ' ')}</td>
                    <td className={`px-4 py-2.5 font-semibold ${m.quantity_delta >= 0 ? 'text-emerald-700' : 'text-red-700'}`}>
                      {m.quantity_delta >= 0 ? `+${m.quantity_delta}` : m.quantity_delta}
                    </td>
                    <td className="px-4 py-2.5 tabular-nums">{m.quantity_before} → {m.quantity_after}</td>
                    <td className="px-4 py-2.5 text-slate-500">{m.notes || m.reference_id || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <Modal open={adjustOpen} onClose={() => setAdjustOpen(false)} title="Adjust Inventory Stock">
        <form onSubmit={handleAdjust} className="space-y-3">
          <div>
            <label className="label">Warehouse</label>
            <select className="input" required value={adjForm.warehouse} onChange={(e) => setAdjForm({ ...adjForm, warehouse: e.target.value })}>
              {warehouses.map((w: any) => <option key={w.id} value={w.id}>{w.name} ({w.code})</option>)}
            </select>
          </div>
          <div>
            <label className="label">Product Variant</label>
            <select className="input" required value={adjForm.variant} onChange={(e) => setAdjForm({ ...adjForm, variant: e.target.value })}>
              {variants.map((v: any) => <option key={v.id} value={v.id}>{v.sku} — {v.product_name} ({v.size_name}/{v.color_name})</option>)}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label">Quantity Delta (+/-)</label>
              <input type="number" className="input" required value={adjForm.quantity_delta} onChange={(e) => setAdjForm({ ...adjForm, quantity_delta: e.target.value })} />
            </div>
            <div>
              <label className="label">Reason Type</label>
              <select className="input" value={adjForm.movement_type} onChange={(e) => setAdjForm({ ...adjForm, movement_type: e.target.value })}>
                <option value="adjustment">Manual Adjustment</option>
                <option value="in_purchase">Stock In</option>
                <option value="damaged">Damaged</option>
                <option value="lost">Lost</option>
              </select>
            </div>
          </div>
          <div>
            <label className="label">Notes</label>
            <input className="input" value={adjForm.notes} onChange={(e) => setAdjForm({ ...adjForm, notes: e.target.value })} placeholder="Cycle count correction" />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setAdjustOpen(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Apply Adjustment</button>
          </div>
        </form>
      </Modal>

      <Modal open={transferOpen} onClose={() => setTransferOpen(false)} title="Create Stock Transfer">
        <form onSubmit={handleTransfer} className="space-y-3">
          <div>
            <label className="label">Source Warehouse</label>
            <select className="input" required value={trfForm.source_warehouse} onChange={(e) => setTrfForm({ ...trfForm, source_warehouse: e.target.value })}>
              {warehouses.map((w: any) => <option key={w.id} value={w.id}>{w.name}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Destination Warehouse</label>
            <select className="input" required value={trfForm.destination_warehouse} onChange={(e) => setTrfForm({ ...trfForm, destination_warehouse: e.target.value })}>
              {warehouses.map((w: any) => <option key={w.id} value={w.id}>{w.name}</option>)}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label">Variant</label>
              <select className="input" required value={trfForm.variant} onChange={(e) => setTrfForm({ ...trfForm, variant: e.target.value })}>
                {variants.map((v: any) => <option key={v.id} value={v.id}>{v.sku}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Quantity</label>
              <input type="number" min="1" className="input" required value={trfForm.quantity} onChange={(e) => setTrfForm({ ...trfForm, quantity: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="label">Notes</label>
            <input className="input" value={trfForm.notes} onChange={(e) => setTrfForm({ ...trfForm, notes: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setTransferOpen(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Submit Transfer</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
