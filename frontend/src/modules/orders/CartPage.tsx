import React, { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Link, useNavigate } from 'react-router-dom'
import { Trash2, Tag, ShoppingBag } from 'lucide-react'
import { api } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { EmptyState, LoadingState } from '@/components/ui/EmptyState'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage, formatCurrency } from '@/utils/format'

export function CartPage() {
  const { showToast } = useToast()
  const qc = useQueryClient()
  const navigate = useNavigate()
  const [couponCode, setCouponCode] = useState('')
  const [address, setAddress] = useState('')
  const [paymentMethod, setPaymentMethod] = useState('upi')
  const [checkingOut, setCheckingOut] = useState(false)

  const { data: cart, isLoading } = useQuery({
    queryKey: ['cart'],
    queryFn: async () => (await api.get('/cart/')).data,
  })

  const updateQty = async (itemId: number, quantity: number) => {
    try {
      await api.patch(`/cart/items/${itemId}/`, { quantity })
      qc.invalidateQueries({ queryKey: ['cart'] })
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const removeItem = async (itemId: number) => {
    try {
      await api.delete(`/cart/items/${itemId}/`)
      qc.invalidateQueries({ queryKey: ['cart'] })
      showToast('Item removed.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const applyCoupon = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/cart/apply-coupon/', { code: couponCode })
      qc.invalidateQueries({ queryKey: ['cart'] })
      showToast(couponCode ? 'Coupon applied.' : 'Coupon removed.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const checkout = async (e: React.FormEvent) => {
    e.preventDefault()
    setCheckingOut(true)
    try {
      const res = await api.post('/orders/', {
        payment_method: paymentMethod,
        shipping_address: address,
        mark_paid: true,
      })
      qc.invalidateQueries({ queryKey: ['cart'] })
      qc.invalidateQueries({ queryKey: ['orders'] })
      showToast(`Order ${res.data.order_number} placed!`)
      navigate('/orders')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    } finally {
      setCheckingOut(false)
    }
  }

  if (isLoading) return <LoadingState />

  const items = cart?.items || []

  return (
    <div className="space-y-5">
      <PageHeader
        title="Shopping Cart"
        subtitle="Review items, apply promotional coupons, and complete checkout."
        actions={<Link to="/shop" className="btn-secondary text-xs">Continue Shopping</Link>}
      />

      {items.length === 0 ? (
        <div className="card">
          <EmptyState
            title="Your cart is empty"
            description="Browse the storefront to add clothing items."
            action={<Link to="/shop" className="btn-primary text-xs"><ShoppingBag className="h-3.5 w-3.5" /> Browse Products</Link>}
          />
        </div>
      ) : (
        <div className="grid gap-6 lg:grid-cols-3">
          <div className="lg:col-span-2 card divide-y divide-slate-100">
            {items.map((item: any) => (
              <div key={item.id} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <p className="text-sm font-semibold text-slate-900">{item.product_name}</p>
                  <p className="text-xs text-slate-500">
                    {item.size_name} / {item.color_name} • <span className="font-mono">{item.variant_sku}</span>
                  </p>
                  <p className="text-xs text-slate-600 mt-1">{formatCurrency(item.unit_price)} each</p>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex items-center border border-slate-300 rounded">
                    <button type="button" onClick={() => updateQty(item.id, item.quantity - 1)} className="px-2.5 py-1 text-xs hover:bg-slate-100">-</button>
                    <span className="px-3 py-1 text-xs font-medium">{item.quantity}</span>
                    <button type="button" onClick={() => updateQty(item.id, item.quantity + 1)} className="px-2.5 py-1 text-xs hover:bg-slate-100">+</button>
                  </div>
                  <span className="text-sm font-semibold w-24 text-right tabular-nums">{formatCurrency(item.line_total)}</span>
                  <button type="button" onClick={() => removeItem(item.id)} className="p-1.5 text-red-600 hover:bg-red-50 rounded" aria-label="Remove item">
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>

          <div className="space-y-4">
            <form onSubmit={applyCoupon} className="card p-4 space-y-2">
              <label className="label flex items-center gap-1.5"><Tag className="h-3.5 w-3.5" /> Discount Coupon</label>
              <div className="flex gap-2">
                <input className="input font-mono uppercase" placeholder="WELCOME10" value={couponCode} onChange={(e) => setCouponCode(e.target.value)} />
                <button type="submit" className="btn-secondary text-xs shrink-0">Apply</button>
              </div>
              {cart?.coupon_code && <p className="text-[11px] text-emerald-700">Applied: {cart.coupon_code}</p>}
            </form>

            <form onSubmit={checkout} className="card p-4 space-y-3">
              <h2 className="text-sm font-semibold text-slate-900">Order Summary</h2>
              <div className="space-y-1.5 text-xs">
                <div className="flex justify-between"><span className="text-slate-500">Subtotal</span><span>{formatCurrency(cart.subtotal)}</span></div>
                <div className="flex justify-between"><span className="text-slate-500">Discount</span><span className="text-emerald-700">-{formatCurrency(cart.discount_amount)}</span></div>
                <div className="flex justify-between"><span className="text-slate-500">Tax (12% GST)</span><span>{formatCurrency(cart.tax_amount)}</span></div>
                <div className="flex justify-between"><span className="text-slate-500">Shipping</span><span>{formatCurrency(cart.shipping_amount)}</span></div>
                <div className="border-t border-slate-200 pt-2 flex justify-between text-sm font-semibold text-slate-900">
                  <span>Total</span><span>{formatCurrency(cart.total)}</span>
                </div>
              </div>

              <div>
                <label className="label">Shipping Address</label>
                <textarea className="input" required rows={2} value={address} onChange={(e) => setAddress(e.target.value)} placeholder="Street, City, State, PIN" />
              </div>
              <div>
                <label className="label">Payment Method (Sandbox)</label>
                <select className="input" value={paymentMethod} onChange={(e) => setPaymentMethod(e.target.value)}>
                  <option value="upi">UPI</option>
                  <option value="card">Card (Sandbox)</option>
                  <option value="cash">Cash on Delivery</option>
                  <option value="bank_transfer">Bank Transfer</option>
                </select>
              </div>
              <button type="submit" disabled={checkingOut} className="btn-primary w-full">
                {checkingOut ? 'Placing order...' : 'Place Order'}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
