import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { ShoppingCart, Search, Shirt } from 'lucide-react'
import { api, unpackList } from '@/services/api'
import type { Product } from '@/types'
import { PageHeader } from '@/components/ui/PageHeader'
import { LoadingState } from '@/components/ui/EmptyState'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatCurrency } from '@/utils/format'

export function ShopPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const [search, setSearch] = useState('')
  const [selectedVariant, setSelectedVariant] = useState<Record<number, number>>({})

  const { data: products = [], isLoading } = useQuery({
    queryKey: ['shop-products', search],
    queryFn: async () =>
      unpackList<Product>(
        (await api.get('/products/', { params: { status: 'active', search: search || undefined, page_size: 50 } })).data
      ),
  })

  const addToCart = async (product: Product) => {
    const variantId = selectedVariant[product.id] || product.variants?.[0]?.id
    if (!variantId) {
      showToast('No variant available for this product.', 'error')
      return
    }
    try {
      await api.post('/cart/items/', { variant: variantId, quantity: 1 })
      qc.invalidateQueries({ queryKey: ['cart'] })
      showToast(`Added ${product.name} to cart.`)
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader
        title="Storefront"
        subtitle="Browse active clothing collections, pick size and color, and add to cart."
        actions={
          <Link to="/cart" className="btn-primary text-xs">
            <ShoppingCart className="h-3.5 w-3.5" /> Go to Cart
          </Link>
        }
      />

      <div className="card p-3">
        <div className="relative">
          <Search className="h-4 w-4 text-slate-400 absolute left-3 top-2.5" />
          <input className="input pl-9" placeholder="Search clothing items..." value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
      </div>

      {isLoading ? (
        <LoadingState />
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {products.map((p) => {
            const activeVariantId = selectedVariant[p.id] || p.variants?.[0]?.id
            const activeVariant = p.variants?.find((v) => v.id === activeVariantId)
            return (
              <div key={p.id} className="card overflow-hidden flex flex-col">
                <div className="h-40 bg-slate-100 flex items-center justify-center border-b border-slate-200 text-slate-400">
                  <Shirt className="h-12 w-12" strokeWidth={1.25} />
                </div>
                <div className="p-4 flex-1 flex flex-col">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <p className="text-[11px] uppercase tracking-wide text-slate-500">{p.category_name}</p>
                      <h3 className="text-sm font-semibold text-slate-900">{p.name}</h3>
                    </div>
                    <span className="text-sm font-semibold text-slate-900 tabular-nums">
                      {formatCurrency(activeVariant?.effective_price || p.retail_price)}
                    </span>
                  </div>
                  <p className="mt-1.5 text-xs text-slate-500 line-clamp-2">{p.description}</p>
                  <p className="mt-2 text-[11px] text-slate-500">Fabric: {p.fabric || 'Cotton'}</p>

                  {p.variants?.length > 0 && (
                    <div className="mt-3">
                      <label className="label">Size / Color</label>
                      <select
                        className="input text-xs py-1.5"
                        value={activeVariantId}
                        onChange={(e) => setSelectedVariant({ ...selectedVariant, [p.id]: Number(e.target.value) })}
                      >
                        {p.variants.map((v) => (
                          <option key={v.id} value={v.id}>
                            {v.size_name} / {v.color_name} ({v.stock_quantity} in stock)
                          </option>
                        ))}
                      </select>
                    </div>
                  )}

                  <button
                    type="button"
                    onClick={() => addToCart(p)}
                    disabled={!p.variants?.length}
                    className="btn-primary text-xs w-full mt-4"
                  >
                    <ShoppingCart className="h-3.5 w-3.5" /> Add to Cart
                  </button>
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
