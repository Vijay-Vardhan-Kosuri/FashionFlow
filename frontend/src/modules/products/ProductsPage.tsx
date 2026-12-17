import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Plus, Download, Search, Edit2, Trash2, CheckCircle, Archive, Layers } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import type { Product } from '@/types'
import { PageHeader } from '@/components/ui/PageHeader'
import { Modal } from '@/components/ui/Modal'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { LoadingState, EmptyState } from '@/components/ui/EmptyState'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatCurrency } from '@/utils/format'

export function ProductsPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<Product | null>(null)
  const [variantProduct, setVariantProduct] = useState<Product | null>(null)

  const [form, setForm] = useState({
    name: '',
    sku: '',
    category: '',
    brand: '',
    gender: 'unisex',
    season: 'all_season',
    status: 'draft',
    fabric: '',
    material_composition: '',
    retail_price: '',
    purchase_price: '',
    wholesale_price: '',
    description: '',
  })

  const [vForm, setVForm] = useState({ size: '', color: '', sku: '', price: '', cost_price: '' })

  const { data: products = [], isLoading } = useQuery({
    queryKey: ['products', search, statusFilter],
    queryFn: async () =>
      unpackList<Product>(
        (await api.get('/products/', { params: { search: search || undefined, status: statusFilter || undefined, page_size: 100 } })).data
      ),
  })

  const { data: categories = [] } = useQuery({
    queryKey: ['categories'],
    queryFn: async () => unpackList<any>((await api.get('/products/categories/')).data),
  })

  const { data: brands = [] } = useQuery({
    queryKey: ['brands'],
    queryFn: async () => unpackList<any>((await api.get('/products/brands/')).data),
  })

  const { data: sizes = [] } = useQuery({
    queryKey: ['sizes'],
    queryFn: async () => unpackList<any>((await api.get('/products/sizes/')).data),
  })

  const { data: colors = [] } = useQuery({
    queryKey: ['colors'],
    queryFn: async () => unpackList<any>((await api.get('/products/colors/')).data),
  })

  const openCreate = () => {
    setEditing(null)
    setForm({
      name: '',
      sku: '',
      category: String(categories[0]?.id || ''),
      brand: String(brands[0]?.id || ''),
      gender: 'unisex',
      season: 'all_season',
      status: 'draft',
      fabric: '',
      material_composition: '',
      retail_price: '999',
      purchase_price: '450',
      wholesale_price: '720',
      description: '',
    })
    setModalOpen(true)
  }

  const openEdit = (p: Product) => {
    setEditing(p)
    setForm({
      name: p.name,
      sku: p.sku,
      category: String(p.category),
      brand: p.brand ? String(p.brand) : '',
      gender: p.gender,
      season: p.season,
      status: p.status,
      fabric: p.fabric,
      material_composition: p.material_composition,
      retail_price: p.retail_price,
      purchase_price: p.purchase_price,
      wholesale_price: p.wholesale_price,
      description: p.description,
    })
    setModalOpen(true)
  }

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault()
    const payload = {
      ...form,
      category: Number(form.category),
      brand: form.brand ? Number(form.brand) : null,
      base_price: form.retail_price,
    }
    try {
      if (editing) {
        await api.patch(`/products/${editing.id}/`, payload)
        showToast('Product updated.')
      } else {
        await api.post('/products/', payload)
        showToast('Product created.')
      }
      setModalOpen(false)
      qc.invalidateQueries({ queryKey: ['products'] })
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const handleAction = async (id: number, action: 'publish' | 'archive') => {
    try {
      await api.post(`/products/${id}/${action}/`)
      showToast(`Product ${action === 'publish' ? 'published' : 'archived'}.`)
      qc.invalidateQueries({ queryKey: ['products'] })
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const handleDelete = async (id: number) => {
    if (!window.confirm('Archive/delete this product?')) return
    try {
      await api.delete(`/products/${id}/`)
      showToast('Product removed.')
      qc.invalidateQueries({ queryKey: ['products'] })
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const handleExportCsv = async () => {
    try {
      const res = await api.get('/products/export-csv/', { responseType: 'blob' })
      const url = URL.createObjectURL(res.data)
      const a = document.createElement('a')
      a.href = url
      a.download = 'fashionflow_products.csv'
      a.click()
      URL.revokeObjectURL(url)
      showToast('Products exported as CSV.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const handleAddVariant = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!variantProduct) return
    try {
      await api.post('/products/variants/', {
        product: variantProduct.id,
        size: Number(vForm.size),
        color: Number(vForm.color),
        sku: vForm.sku || `${variantProduct.sku}-${vForm.size}-${vForm.color}`,
        price: vForm.price || variantProduct.retail_price,
        cost_price: vForm.cost_price || variantProduct.purchase_price,
      })
      showToast('Variant added.')
      setVForm({ size: '', color: '', sku: '', price: '', cost_price: '' })
      qc.invalidateQueries({ queryKey: ['products'] })
      setVariantProduct(null)
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Product Catalogue"
        subtitle="Manage clothing products, SKUs, pricing, fabric details, and size/color variants."
        actions={
          <>
            <PermissionGate permission="products.export">
              <button type="button" onClick={handleExportCsv} className="btn-secondary text-xs">
                <Download className="h-3.5 w-3.5" /> Export CSV
              </button>
            </PermissionGate>
            <PermissionGate permission="products.create">
              <button type="button" onClick={openCreate} className="btn-primary text-xs">
                <Plus className="h-3.5 w-3.5" /> Add Product
              </button>
            </PermissionGate>
          </>
        }
      />

      <div className="card p-3 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="h-4 w-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            className="input pl-9"
            placeholder="Search by product name, SKU, or fabric..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
        <select className="input sm:w-44" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="active">Active</option>
          <option value="draft">Draft</option>
          <option value="archived">Archived</option>
        </select>
      </div>

      <div className="card overflow-hidden">
        {isLoading ? (
          <LoadingState />
        ) : products.length === 0 ? (
          <EmptyState title="No products found" description="Create your first clothing product to get started." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase tracking-wide">
                <tr>
                  <th className="px-4 py-3 font-medium">Product</th>
                  <th className="px-4 py-3 font-medium">SKU</th>
                  <th className="px-4 py-3 font-medium">Category</th>
                  <th className="px-4 py-3 font-medium">Retail Price</th>
                  <th className="px-4 py-3 font-medium">Margin</th>
                  <th className="px-4 py-3 font-medium">Variants</th>
                  <th className="px-4 py-3 font-medium">Stock</th>
                  <th className="px-4 py-3 font-medium">Status</th>
                  <th className="px-4 py-3 font-medium text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {products.map((p) => (
                  <tr key={p.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3">
                      <p className="font-medium text-slate-900">{p.name}</p>
                      <p className="text-[11px] text-slate-500">{p.brand_name || '—'} • {p.gender}</p>
                    </td>
                    <td className="px-4 py-3 font-mono text-slate-700">{p.sku}</td>
                    <td className="px-4 py-3 text-slate-700">{p.category_name}</td>
                    <td className="px-4 py-3 font-medium text-slate-900 tabular-nums">{formatCurrency(p.retail_price)}</td>
                    <td className="px-4 py-3 text-slate-600 tabular-nums">{p.profit_margin}%</td>
                    <td className="px-4 py-3 text-slate-700">{p.variants?.length || 0}</td>
                    <td className="px-4 py-3 font-medium tabular-nums">{p.total_stock}</td>
                    <td className="px-4 py-3"><StatusBadge status={p.status} /></td>
                    <td className="px-4 py-3">
                      <div className="flex items-center justify-end gap-1">
                        <PermissionGate permission="products.create">
                          <button
                            type="button"
                            title="Manage Variants"
                            onClick={() => {
                              setVariantProduct(p)
                              setVForm({
                                size: String(sizes[0]?.id || ''),
                                color: String(colors[0]?.id || ''),
                                sku: '',
                                price: p.retail_price,
                                cost_price: p.purchase_price,
                              })
                            }}
                            className="p-1.5 rounded text-slate-600 hover:bg-slate-100"
                          >
                            <Layers className="h-3.5 w-3.5" />
                          </button>
                        </PermissionGate>
                        <PermissionGate permission="products.update">
                          <button type="button" title="Edit" onClick={() => openEdit(p)} className="p-1.5 rounded text-slate-600 hover:bg-slate-100">
                            <Edit2 className="h-3.5 w-3.5" />
                          </button>
                          {p.status !== 'active' ? (
                            <button type="button" title="Publish" onClick={() => handleAction(p.id, 'publish')} className="p-1.5 rounded text-emerald-600 hover:bg-emerald-50">
                              <CheckCircle className="h-3.5 w-3.5" />
                            </button>
                          ) : (
                            <button type="button" title="Archive" onClick={() => handleAction(p.id, 'archive')} className="p-1.5 rounded text-amber-600 hover:bg-amber-50">
                              <Archive className="h-3.5 w-3.5" />
                            </button>
                          )}
                        </PermissionGate>
                        <PermissionGate permission="products.delete">
                          <button type="button" title="Delete" onClick={() => handleDelete(p.id)} className="p-1.5 rounded text-red-600 hover:bg-red-50">
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        </PermissionGate>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Create/Edit Product Modal */}
      <Modal open={modalOpen} onClose={() => setModalOpen(false)} title={editing ? 'Edit Product' : 'Add New Product'} size="lg">
        <form onSubmit={handleSave} className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-3">
            <div>
              <label className="label">Product Name</label>
              <input className="input" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
            </div>
            <div>
              <label className="label">SKU</label>
              <input className="input font-mono" required value={form.sku} onChange={(e) => setForm({ ...form, sku: e.target.value })} placeholder="FF-SHIRT-010" />
            </div>
            <div>
              <label className="label">Category</label>
              <select className="input" required value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
                <option value="">Select category</option>
                {categories.map((c: any) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Brand</label>
              <select className="input" value={form.brand} onChange={(e) => setForm({ ...form, brand: e.target.value })}>
                <option value="">No Brand</option>
                {brands.map((b: any) => (
                  <option key={b.id} value={b.id}>{b.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="label">Gender</label>
              <select className="input" value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })}>
                <option value="men">Men</option>
                <option value="women">Women</option>
                <option value="kids">Kids</option>
                <option value="unisex">Unisex</option>
              </select>
            </div>
            <div>
              <label className="label">Season</label>
              <select className="input" value={form.season} onChange={(e) => setForm({ ...form, season: e.target.value })}>
                <option value="all_season">All Season</option>
                <option value="spring">Spring</option>
                <option value="summer">Summer</option>
                <option value="autumn">Autumn</option>
                <option value="winter">Winter</option>
              </select>
            </div>
            <div>
              <label className="label">Retail Price (₹)</label>
              <input type="number" step="0.01" required className="input" value={form.retail_price} onChange={(e) => setForm({ ...form, retail_price: e.target.value })} />
            </div>
            <div>
              <label className="label">Purchase Cost (₹)</label>
              <input type="number" step="0.01" required className="input" value={form.purchase_price} onChange={(e) => setForm({ ...form, purchase_price: e.target.value })} />
            </div>
            <div>
              <label className="label">Wholesale Price (₹)</label>
              <input type="number" step="0.01" className="input" value={form.wholesale_price} onChange={(e) => setForm({ ...form, wholesale_price: e.target.value })} />
            </div>
            <div>
              <label className="label">Fabric</label>
              <input className="input" value={form.fabric} onChange={(e) => setForm({ ...form, fabric: e.target.value })} placeholder="100% Cotton" />
            </div>
          </div>
          <div>
            <label className="label">Description</label>
            <textarea className="input" rows={3} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setModalOpen(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">{editing ? 'Save Changes' : 'Create Product'}</button>
          </div>
        </form>
      </Modal>

      {/* Add Variant Modal */}
      <Modal
        open={Boolean(variantProduct)}
        onClose={() => setVariantProduct(null)}
        title={`Variants: ${variantProduct?.name || ''}`}
        subtitle="Existing variants and quick-add form."
        size="lg"
      >
        {variantProduct && (
          <div className="space-y-4">
            <div className="border border-slate-200 rounded-md overflow-hidden">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 border-b border-slate-200">
                  <tr>
                    <th className="px-3 py-2">SKU</th>
                    <th className="px-3 py-2">Size</th>
                    <th className="px-3 py-2">Color</th>
                    <th className="px-3 py-2">Price</th>
                    <th className="px-3 py-2">Stock</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {variantProduct.variants.map((v) => (
                    <tr key={v.id}>
                      <td className="px-3 py-2 font-mono">{v.sku}</td>
                      <td className="px-3 py-2">{v.size_name}</td>
                      <td className="px-3 py-2 flex items-center gap-1.5">
                        <span className="h-3 w-3 rounded-full border border-slate-300" style={{ backgroundColor: v.color_hex }} />
                        {v.color_name}
                      </td>
                      <td className="px-3 py-2">{formatCurrency(v.price)}</td>
                      <td className="px-3 py-2 font-medium">{v.stock_quantity}</td>
                    </tr>
                  ))}
                  {variantProduct.variants.length === 0 && (
                    <tr><td colSpan={5} className="px-3 py-4 text-center text-slate-400">No variants yet.</td></tr>
                  )}
                </tbody>
              </table>
            </div>

            <form onSubmit={handleAddVariant} className="grid sm:grid-cols-3 gap-3 border-t border-slate-200 pt-4">
              <div>
                <label className="label">Size</label>
                <select className="input" required value={vForm.size} onChange={(e) => setVForm({ ...vForm, size: e.target.value })}>
                  {sizes.map((s: any) => <option key={s.id} value={s.id}>{s.name} ({s.size_type})</option>)}
                </select>
              </div>
              <div>
                <label className="label">Color</label>
                <select className="input" required value={vForm.color} onChange={(e) => setVForm({ ...vForm, color: e.target.value })}>
                  {colors.map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
              </div>
              <div>
                <label className="label">Price (₹)</label>
                <input type="number" step="0.01" className="input" value={vForm.price} onChange={(e) => setVForm({ ...vForm, price: e.target.value })} />
              </div>
              <div className="sm:col-span-3 flex justify-end gap-2">
                <button type="submit" className="btn-primary text-xs">Add Variant</button>
              </div>
            </form>
          </div>
        )}
      </Modal>
    </div>
  )
}
