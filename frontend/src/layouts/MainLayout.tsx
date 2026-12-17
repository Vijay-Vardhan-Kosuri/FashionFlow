import React, { useState } from 'react'
import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import {
  LayoutDashboard,
  Shirt,
  Palette,
  Boxes,
  Warehouse,
  Truck,
  ClipboardList,
  Users,
  ShoppingBag,
  ShoppingCart,
  Package,
  RotateCcw,
  CreditCard,
  Tag,
  Send,
  FileBarChart2,
  Bell,
  ShieldCheck,
  UserCog,
  ScrollText,
  Settings,
  LogOut,
  Menu,
  X,
  ChevronLeft,
  ChevronRight,
  User as UserIcon,
} from 'lucide-react'
import { useAuth } from '@/context/AuthContext'
import { api, unpackList } from '@/services/api'

interface NavItem {
  to: string
  label: string
  icon: React.ReactNode
  permission?: string
  group: string
}

const NAV_ITEMS: NavItem[] = [
  { to: '/', label: 'Dashboard', icon: <LayoutDashboard className="h-4 w-4" />, permission: 'dashboard.view', group: 'Overview' },
  { to: '/shop', label: 'Storefront', icon: <ShoppingBag className="h-4 w-4" />, permission: 'products.view', group: 'Overview' },
  { to: '/cart', label: 'Shopping Cart', icon: <ShoppingCart className="h-4 w-4" />, group: 'Overview' },

  { to: '/products', label: 'Products', icon: <Shirt className="h-4 w-4" />, permission: 'products.view', group: 'Catalogue' },
  { to: '/sizes-colors', label: 'Sizes & Colors', icon: <Palette className="h-4 w-4" />, permission: 'products.view', group: 'Catalogue' },

  { to: '/inventory', label: 'Inventory', icon: <Boxes className="h-4 w-4" />, permission: 'inventory.view', group: 'Operations' },
  { to: '/warehouses', label: 'Warehouses', icon: <Warehouse className="h-4 w-4" />, permission: 'warehouses.view', group: 'Operations' },
  { to: '/suppliers', label: 'Suppliers', icon: <Truck className="h-4 w-4" />, permission: 'suppliers.view', group: 'Operations' },
  { to: '/procurement', label: 'Purchase Orders', icon: <ClipboardList className="h-4 w-4" />, permission: 'procurement.view', group: 'Operations' },

  { to: '/orders', label: 'Orders', icon: <Package className="h-4 w-4" />, group: 'Commerce' },
  { to: '/customers', label: 'Customers', icon: <Users className="h-4 w-4" />, permission: 'customers.view', group: 'Commerce' },
  { to: '/returns', label: 'Returns & Exchanges', icon: <RotateCcw className="h-4 w-4" />, group: 'Commerce' },
  { to: '/shipping', label: 'Shipping', icon: <Send className="h-4 w-4" />, permission: 'shipping.view', group: 'Commerce' },
  { to: '/payments', label: 'Payments & Finance', icon: <CreditCard className="h-4 w-4" />, permission: 'payments.view', group: 'Commerce' },
  { to: '/discounts', label: 'Discounts & Offers', icon: <Tag className="h-4 w-4" />, permission: 'discounts.view', group: 'Commerce' },

  { to: '/reports', label: 'Reports & Exports', icon: <FileBarChart2 className="h-4 w-4" />, permission: 'reports.view', group: 'Insights' },
  { to: '/notifications', label: 'Notifications', icon: <Bell className="h-4 w-4" />, group: 'Insights' },

  { to: '/users', label: 'Users & Staff', icon: <UserCog className="h-4 w-4" />, permission: 'users.view', group: 'Administration' },
  { to: '/rbac', label: 'Roles & Permissions', icon: <ShieldCheck className="h-4 w-4" />, permission: 'roles.view', group: 'Administration' },
  { to: '/audit', label: 'Audit Logs', icon: <ScrollText className="h-4 w-4" />, permission: 'audit.view', group: 'Administration' },
  { to: '/settings', label: 'Settings', icon: <Settings className="h-4 w-4" />, permission: 'settings.manage', group: 'Administration' },
]

export function MainLayout() {
  const { user, logout, hasPermission } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [collapsed, setCollapsed] = useState(false)
  const [mobileOpen, setMobileOpen] = useState(false)
  const [notifOpen, setNotifOpen] = useState(false)
  const [menuOpen, setMenuOpen] = useState(false)

  const { data: unreadData } = useQuery({
    queryKey: ['notifications-unread'],
    queryFn: async () => (await api.get('/notifications/unread-count/')).data,
    refetchInterval: 30000,
    enabled: Boolean(user),
  })

  const { data: notifList } = useQuery({
    queryKey: ['notifications-preview'],
    queryFn: async () => unpackList<any>((await api.get('/notifications/')).data),
    enabled: notifOpen && Boolean(user),
  })

  const visibleItems = NAV_ITEMS.filter((item) => !item.permission || hasPermission(item.permission))
  const groups = Array.from(new Set(visibleItems.map((i) => i.group)))

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const currentLabel =
    NAV_ITEMS.find((i) => (i.to === '/' ? location.pathname === '/' : location.pathname.startsWith(i.to)))?.label ||
    (location.pathname === '/profile' ? 'Profile' : 'FashionFlow')

  const sidebarContent = (
    <div className="flex h-full flex-col bg-slate-900 text-slate-200">
      <div className="flex h-14 items-center justify-between border-b border-slate-800 px-4">
        <Link to="/" className="flex items-center gap-2 font-semibold text-white">
          <div className="flex h-7 w-7 items-center justify-center rounded bg-white text-slate-900 text-xs font-bold">
            FF
          </div>
          {!collapsed && <span className="text-sm tracking-tight">FashionFlow</span>}
        </Link>
        <button
          type="button"
          onClick={() => setCollapsed((c) => !c)}
          className="hidden lg:inline-flex rounded p-1 text-slate-400 hover:bg-slate-800 hover:text-white"
          aria-label="Toggle sidebar"
        >
          {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
        </button>
        <button
          type="button"
          onClick={() => setMobileOpen(false)}
          className="lg:hidden rounded p-1 text-slate-400 hover:text-white"
          aria-label="Close navigation"
        >
          <X className="h-4 w-4" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-2 py-3 space-y-4">
        {groups.map((group) => (
          <div key={group}>
            {!collapsed && (
              <div className="px-2.5 mb-1 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                {group}
              </div>
            )}
            <div className="space-y-0.5">
              {visibleItems
                .filter((i) => i.group === group)
                .map((item) => {
                  const active = item.to === '/' ? location.pathname === '/' : location.pathname.startsWith(item.to)
                  return (
                    <Link
                      key={item.to}
                      to={item.to}
                      onClick={() => setMobileOpen(false)}
                      title={collapsed ? item.label : undefined}
                      className={`flex items-center gap-2.5 rounded-md px-2.5 py-2 text-xs font-medium transition-colors ${
                        active
                          ? 'bg-slate-800 text-white'
                          : 'text-slate-300 hover:bg-slate-800/70 hover:text-white'
                      }`}
                    >
                      <span className="shrink-0">{item.icon}</span>
                      {!collapsed && <span className="truncate">{item.label}</span>}
                    </Link>
                  )
                })}
            </div>
          </div>
        ))}
      </nav>

      <div className="border-t border-slate-800 p-3">
        {!collapsed && (
          <div className="mb-2 px-1">
            <p className="truncate text-xs font-medium text-white">{user?.full_name || user?.email}</p>
            <p className="truncate text-[11px] text-slate-400">
              {user?.roles?.[0]?.role__name || user?.user_type || 'Member'}
            </p>
          </div>
        )}
        <button
          type="button"
          onClick={handleLogout}
          className="flex w-full items-center justify-center gap-2 rounded-md border border-slate-700 px-2.5 py-1.5 text-xs font-medium text-slate-200 hover:bg-slate-800"
        >
          <LogOut className="h-3.5 w-3.5" />
          {!collapsed && 'Sign Out'}
        </button>
      </div>
    </div>
  )

  return (
    <div className="flex h-screen overflow-hidden bg-slate-50">
      {/* Desktop Sidebar */}
      <aside className={`hidden lg:block shrink-0 transition-all duration-150 ${collapsed ? 'w-16' : 'w-60'}`}>
        {sidebarContent}
      </aside>

      {/* Mobile Sidebar */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="w-60 shrink-0">{sidebarContent}</div>
          <div className="flex-1 bg-slate-900/50" onClick={() => setMobileOpen(false)} />
        </div>
      )}

      {/* Main Content */}
      <div className="flex flex-1 flex-col min-w-0 overflow-hidden">
        <header className="flex h-14 shrink-0 items-center justify-between border-b border-slate-200 bg-white px-4 lg:px-6">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="lg:hidden rounded p-1.5 text-slate-600 hover:bg-slate-100"
              aria-label="Open menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="flex items-center gap-2 text-xs text-slate-500">
              <Link to="/" className="hover:text-slate-900">FashionFlow</Link>
              <span>/</span>
              <span className="font-medium text-slate-900 truncate">{currentLabel}</span>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {/* Notifications */}
            <div className="relative">
              <button
                type="button"
                onClick={() => {
                  setNotifOpen((o) => !o)
                  setMenuOpen(false)
                }}
                className="relative rounded-md p-2 text-slate-600 hover:bg-slate-100"
                aria-label="Notifications"
              >
                <Bell className="h-4 w-4" />
                {(unreadData?.unread_count ?? 0) > 0 && (
                  <span className="absolute right-1 top-1 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-red-600 px-1 text-[10px] font-semibold text-white">
                    {unreadData.unread_count}
                  </span>
                )}
              </button>
              {notifOpen && (
                <div className="absolute right-0 mt-1 w-80 rounded-lg border border-slate-200 bg-white shadow-lg z-40">
                  <div className="flex items-center justify-between border-b border-slate-100 px-3 py-2">
                    <span className="text-xs font-semibold text-slate-900">Notifications</span>
                    <Link
                      to="/notifications"
                      onClick={() => setNotifOpen(false)}
                      className="text-xs text-blue-600 hover:underline"
                    >
                      View all
                    </Link>
                  </div>
                  <div className="max-h-72 overflow-y-auto divide-y divide-slate-100">
                    {(notifList || []).slice(0, 5).map((n: any) => (
                      <div key={n.id} className={`px-3 py-2.5 text-xs ${n.is_read ? '' : 'bg-slate-50'}`}>
                        <p className="font-medium text-slate-900">{n.title}</p>
                        <p className="mt-0.5 text-slate-500 line-clamp-2">{n.message}</p>
                      </div>
                    ))}
                    {(!notifList || notifList.length === 0) && (
                      <p className="px-3 py-6 text-center text-xs text-slate-400">No notifications</p>
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* Profile Menu */}
            <div className="relative">
              <button
                type="button"
                onClick={() => {
                  setMenuOpen((o) => !o)
                  setNotifOpen(false)
                }}
                className="flex items-center gap-2 rounded-md border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
              >
                <UserIcon className="h-3.5 w-3.5" />
                <span className="hidden sm:inline max-w-[140px] truncate">{user?.full_name || user?.email}</span>
              </button>
              {menuOpen && (
                <div className="absolute right-0 mt-1 w-48 rounded-lg border border-slate-200 bg-white py-1 shadow-lg z-40">
                  <Link
                    to="/profile"
                    onClick={() => setMenuOpen(false)}
                    className="block px-3 py-2 text-xs text-slate-700 hover:bg-slate-50"
                  >
                    My Profile & Security
                  </Link>
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="block w-full px-3 py-2 text-left text-xs text-red-600 hover:bg-red-50"
                  >
                    Sign Out
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto p-4 lg:p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
