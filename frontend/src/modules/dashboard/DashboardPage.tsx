import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  AreaChart,
  Area,
} from 'recharts'
import {
  IndianRupee,
  ShoppingBag,
  Shirt,
  Users,
  Boxes,
  AlertTriangle,
  RotateCcw,
  ClipboardList,
  RefreshCw,
} from 'lucide-react'
import { api } from '@/services/api'
import type { DashboardData } from '@/types'
import { PageHeader } from '@/components/ui/PageHeader'
import { StatCard } from '@/components/ui/StatCard'
import { LoadingState } from '@/components/ui/EmptyState'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { formatCurrency } from '@/utils/format'
import { useAuth } from '@/context/AuthContext'

export function DashboardPage() {
  const { user, hasPermission } = useAuth()
  const { data, isLoading, isError, error, refetch, isFetching } = useQuery<DashboardData>({
    queryKey: ['dashboard-overview'],
    queryFn: async () => (await api.get('/analytics/dashboard/')).data,
  })

  if (isLoading) return <LoadingState label="Loading business analytics..." />
  if (isError || !data?.kpis) {
    return (
      <div className="card p-8 text-center max-w-md mx-auto mt-10 space-y-3">
        <p className="text-sm font-semibold text-slate-900">Unable to load dashboard analytics</p>
        <p className="text-xs text-slate-500">
          {(error as Error)?.message || 'Please make sure the backend API is running on http://127.0.0.1:8000.'}
        </p>
        <button type="button" onClick={() => refetch()} className="btn-primary text-xs">
          <RefreshCw className="h-3.5 w-3.5" /> Retry
        </button>
      </div>
    )
  }

  const { kpis } = data
  const ordersByStatus = Array.isArray(data.orders_by_status) ? data.orders_by_status : []
  const revenueByDay = Array.isArray(data.revenue_by_day) ? data.revenue_by_day : []
  const topProducts = Array.isArray(data.top_products) ? data.top_products : []
  const categoryPerf = Array.isArray(data.category_performance) ? data.category_performance : []
  const warehouseCap = Array.isArray(data.warehouse_capacity) ? data.warehouse_capacity : []
  const roleName = user?.roles?.[0]?.role__name || user?.user_type || 'Member'

  return (
    <div className="space-y-6">
      <PageHeader
        title="Business Overview"
        subtitle={`Signed in as ${user?.full_name || user?.email} • ${roleName}`}
        actions={
          <>
            <button type="button" onClick={() => refetch()} className="btn-secondary text-xs">
              <RefreshCw className={`h-3.5 w-3.5 ${isFetching ? 'animate-spin' : ''}`} />
              Refresh
            </button>
            {hasPermission('products.create') && (
              <Link to="/products" className="btn-primary text-xs">Manage Products</Link>
            )}
            {hasPermission('orders.view') && (
              <Link to="/orders" className="btn-secondary text-xs">View Orders</Link>
            )}
          </>
        }
      />

      {/* Primary KPI Grid */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Total Revenue"
          value={formatCurrency(kpis.total_revenue)}
          hint={`Net profit est. ${formatCurrency(kpis.net_profit)}`}
          icon={<IndianRupee className="h-4 w-4" />}
        />
        <StatCard
          label="Total Orders"
          value={kpis.total_orders}
          hint={`${kpis.pending_returns} pending return(s)`}
          icon={<ShoppingBag className="h-4 w-4" />}
        />
        <StatCard
          label="Inventory Value"
          value={formatCurrency(kpis.total_inventory_value)}
          hint={`${kpis.total_stock_units.toLocaleString()} units across ${kpis.total_warehouses} hubs`}
          icon={<Boxes className="h-4 w-4" />}
        />
        <StatCard
          label="Low Stock Alerts"
          value={kpis.low_stock_alerts + kpis.out_of_stock_alerts}
          hint={`${kpis.out_of_stock_alerts} out of stock • ${kpis.low_stock_alerts} low`}
          icon={<AlertTriangle className="h-4 w-4" />}
        />
      </div>

      {/* Secondary KPI Grid */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Products / Variants" value={`${kpis.total_products} / ${kpis.total_variants}`} icon={<Shirt className="h-4 w-4" />} />
        <StatCard label="Customers" value={kpis.total_customers} hint={`${kpis.total_employees} staff members`} icon={<Users className="h-4 w-4" />} />
        <StatCard label="Pending POs" value={kpis.pending_purchase_orders} hint={`${kpis.total_suppliers} active suppliers`} icon={<ClipboardList className="h-4 w-4" />} />
        <StatCard label="Pending Transfers" value={kpis.pending_transfers} hint={`${kpis.pending_returns} return requests`} icon={<RotateCcw className="h-4 w-4" />} />
      </div>

      {/* Charts */}
      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Revenue Trend</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={revenueByDay}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v: number) => formatCurrency(v)} />
                <Area type="monotone" dataKey="revenue" stroke="#0f172a" fill="#e2e8f0" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-4">Category Revenue</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={categoryPerf}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="category" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v: number) => formatCurrency(v)} />
                <Bar dataKey="revenue" fill="#1e293b" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Tables */}
      <div className="grid gap-6 lg:grid-cols-3">
        <div className="card overflow-hidden">
          <div className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-900">Orders by Status</div>
          <div className="divide-y divide-slate-100">
            {ordersByStatus.map((row) => (
              <div key={row.status} className="flex items-center justify-between px-4 py-2.5 text-xs">
                <StatusBadge status={row.status} />
                <span className="font-semibold text-slate-900 tabular-nums">{row.count}</span>
              </div>
            ))}
            {ordersByStatus.length === 0 && <p className="p-4 text-xs text-slate-400">No orders yet.</p>}
          </div>
        </div>

        <div className="card overflow-hidden">
          <div className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-900">Top Selling Products</div>
          <div className="divide-y divide-slate-100">
            {topProducts.map((p) => (
              <div key={p.name} className="flex items-center justify-between px-4 py-2.5 text-xs gap-2">
                <div className="min-w-0">
                  <p className="font-medium text-slate-900 truncate">{p.name}</p>
                  <p className="text-slate-500">{p.units} units sold</p>
                </div>
                <span className="font-semibold text-slate-900 tabular-nums shrink-0">{formatCurrency(p.revenue)}</span>
              </div>
            ))}
            {topProducts.length === 0 && <p className="p-4 text-xs text-slate-400">No sales data yet.</p>}
          </div>
        </div>

        <div className="card overflow-hidden">
          <div className="border-b border-slate-200 px-4 py-3 text-sm font-semibold text-slate-900">Warehouse Capacity</div>
          <div className="p-4 space-y-3">
            {warehouseCap.map((w) => {
              const pct = w.capacity ? Math.min(100, Math.round((w.used / w.capacity) * 100)) : 0
              return (
                <div key={w.code}>
                  <div className="flex items-center justify-between text-xs mb-1">
                    <span className="font-medium text-slate-900">{w.warehouse}</span>
                    <span className="text-slate-500 tabular-nums">{w.used.toLocaleString()} / {w.capacity.toLocaleString()}</span>
                  </div>
                  <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                    <div className="h-full rounded-full bg-slate-800" style={{ width: `${pct}%` }} />
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      </div>
    </div>
  )
}
