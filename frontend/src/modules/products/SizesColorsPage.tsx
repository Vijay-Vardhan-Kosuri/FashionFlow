import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus, Trash2 } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage } from '@/utils/format'

export function SizesColorsPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [sizeForm, setSizeForm] = useState({ name: '', code: '', size_type: 'alpha', sort_order: '10' })
  const [colorForm, setColorForm] = useState({ name: '', code: '', hex_value: '#334155', category: 'Neutral' })

  const { data: sizes = [] } = useQuery({
    queryKey: ['sizes'],
    queryFn: async () => unpackList<any>((await api.get('/products/sizes/')).data),
  })

  const { data: colors = [] } = useQuery({
    queryKey: ['colors'],
    queryFn: async () => unpackList<any>((await api.get('/products/colors/')).data),
  })

  const addSize = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/products/sizes/', { ...sizeForm, sort_order: Number(sizeForm.sort_order) })
      setSizeForm({ name: '', code: '', size_type: 'alpha', sort_order: '10' })
      qc.invalidateQueries({ queryKey: ['sizes'] })
      showToast('Size created.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const addColor = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/products/colors/', colorForm)
      setColorForm({ name: '', code: '', hex_value: '#334155', category: 'Neutral' })
      qc.invalidateQueries({ queryKey: ['colors'] })
      showToast('Color created.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const deleteItem = async (type: 'sizes' | 'colors', id: number) => {
    try {
      await api.delete(`/products/${type}/${id}/`)
      qc.invalidateQueries({ queryKey: [type] })
      showToast('Removed successfully.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Sizes & Colors" subtitle="Configure standard, numeric, shoe, and custom clothing sizes and color swatches." />

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-5 space-y-4">
          <h2 className="text-sm font-semibold text-slate-900">Clothing Sizes</h2>
          <PermissionGate permission="products.create">
            <form onSubmit={addSize} className="grid grid-cols-2 sm:grid-cols-4 gap-2">
              <input className="input" required placeholder="Name (e.g. 34)" value={sizeForm.name} onChange={(e) => setSizeForm({ ...sizeForm, name: e.target.value })} />
              <input className="input" required placeholder="Code (N34)" value={sizeForm.code} onChange={(e) => setSizeForm({ ...sizeForm, code: e.target.value })} />
              <select className="input" value={sizeForm.size_type} onChange={(e) => setSizeForm({ ...sizeForm, size_type: e.target.value })}>
                <option value="alpha">Alpha</option>
                <option value="numeric">Numeric</option>
                <option value="shoe">Shoe</option>
                <option value="custom">Custom</option>
              </select>
              <button type="submit" className="btn-primary text-xs"><Plus className="h-3.5 w-3.5" /> Add</button>
            </form>
          </PermissionGate>
          <div className="divide-y divide-slate-100 border border-slate-200 rounded-md">
            {sizes.map((s: any) => (
              <div key={s.id} className="flex items-center justify-between px-3 py-2 text-xs">
                <div>
                  <span className="font-semibold text-slate-900">{s.name}</span>
                  <span className="ml-2 text-slate-500 font-mono">{s.code}</span>
                  <span className="ml-2 text-slate-400 capitalize">{s.size_type}</span>
                </div>
                <PermissionGate permission="products.delete">
                  <button type="button" onClick={() => deleteItem('sizes', s.id)} className="text-red-600 hover:bg-red-50 p-1 rounded">
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </PermissionGate>
              </div>
            ))}
          </div>
        </div>

        <div className="card p-5 space-y-4">
          <h2 className="text-sm font-semibold text-slate-900">Color Palette</h2>
          <PermissionGate permission="products.create">
            <form onSubmit={addColor} className="grid grid-cols-2 sm:grid-cols-4 gap-2">
              <input className="input" required placeholder="Name" value={colorForm.name} onChange={(e) => setColorForm({ ...colorForm, name: e.target.value })} />
              <input className="input" required placeholder="Code (RED)" value={colorForm.code} onChange={(e) => setColorForm({ ...colorForm, code: e.target.value })} />
              <input type="color" className="h-9 w-full rounded border border-slate-300 p-0.5 cursor-pointer" value={colorForm.hex_value} onChange={(e) => setColorForm({ ...colorForm, hex_value: e.target.value })} />
              <button type="submit" className="btn-primary text-xs"><Plus className="h-3.5 w-3.5" /> Add</button>
            </form>
          </PermissionGate>
          <div className="divide-y divide-slate-100 border border-slate-200 rounded-md">
            {colors.map((c: any) => (
              <div key={c.id} className="flex items-center justify-between px-3 py-2 text-xs">
                <div className="flex items-center gap-2.5">
                  <span className="h-5 w-5 rounded border border-slate-300" style={{ backgroundColor: c.hex_value }} />
                  <span className="font-semibold text-slate-900">{c.name}</span>
                  <span className="font-mono text-slate-500">{c.code}</span>
                  <span className="text-slate-400">{c.hex_value}</span>
                </div>
                <PermissionGate permission="products.delete">
                  <button type="button" onClick={() => deleteItem('colors', c.id)} className="text-red-600 hover:bg-red-50 p-1 rounded">
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </PermissionGate>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
