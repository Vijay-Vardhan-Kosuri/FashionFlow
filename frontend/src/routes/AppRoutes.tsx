import React from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { MainLayout } from '@/layouts/MainLayout'
import { ProtectedRoute } from '@/routes/ProtectedRoute'
import { LoginPage } from '@/modules/authentication/LoginPage'
import { RegisterPage } from '@/modules/authentication/RegisterPage'
import { ForgotPasswordPage } from '@/modules/authentication/ForgotPasswordPage'
import { ProfilePage } from '@/modules/authentication/ProfilePage'
import { DashboardPage } from '@/modules/dashboard/DashboardPage'
import { ProductsPage } from '@/modules/products/ProductsPage'
import { SizesColorsPage } from '@/modules/products/SizesColorsPage'
import { InventoryPage } from '@/modules/inventory/InventoryPage'
import { WarehousesPage } from '@/modules/warehouses/WarehousesPage'
import { SuppliersPage } from '@/modules/suppliers/SuppliersPage'
import { ProcurementPage } from '@/modules/procurement/ProcurementPage'
import { ShopPage } from '@/modules/orders/ShopPage'
import { CartPage } from '@/modules/orders/CartPage'
import { OrdersPage } from '@/modules/orders/OrdersPage'
import { CustomersPage } from '@/modules/customers/CustomersPage'
import { ReturnsPage } from '@/modules/returns/ReturnsPage'
import { ShippingPage } from '@/modules/shipping/ShippingPage'
import { PaymentsPage } from '@/modules/payments/PaymentsPage'
import { DiscountsPage } from '@/modules/discounts/DiscountsPage'
import { ReportsPage } from '@/modules/reports/ReportsPage'
import { NotificationsPage } from '@/modules/notifications/NotificationsPage'
import { UsersPage } from '@/modules/users/UsersPage'
import { RbacPage } from '@/modules/rbac/RbacPage'
import { AuditLogsPage } from '@/modules/audit/AuditLogsPage'
import { SettingsPage } from '@/modules/settings/SettingsPage'

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />

      <Route
        path="/"
        element={
          <ProtectedRoute>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<ProtectedRoute permission="dashboard.view"><DashboardPage /></ProtectedRoute>} />
        <Route path="profile" element={<ProfilePage />} />
        <Route path="shop" element={<ProtectedRoute permission="products.view"><ShopPage /></ProtectedRoute>} />
        <Route path="cart" element={<CartPage />} />
        <Route path="products" element={<ProtectedRoute permission="products.view"><ProductsPage /></ProtectedRoute>} />
        <Route path="sizes-colors" element={<ProtectedRoute permission="products.view"><SizesColorsPage /></ProtectedRoute>} />
        <Route path="inventory" element={<ProtectedRoute permission="inventory.view"><InventoryPage /></ProtectedRoute>} />
        <Route path="warehouses" element={<ProtectedRoute permission="warehouses.view"><WarehousesPage /></ProtectedRoute>} />
        <Route path="suppliers" element={<ProtectedRoute permission="suppliers.view"><SuppliersPage /></ProtectedRoute>} />
        <Route path="procurement" element={<ProtectedRoute permission="procurement.view"><ProcurementPage /></ProtectedRoute>} />
        <Route path="orders" element={<OrdersPage />} />
        <Route path="customers" element={<ProtectedRoute permission="customers.view"><CustomersPage /></ProtectedRoute>} />
        <Route path="returns" element={<ReturnsPage />} />
        <Route path="shipping" element={<ProtectedRoute permission="shipping.view"><ShippingPage /></ProtectedRoute>} />
        <Route path="payments" element={<ProtectedRoute permission="payments.view"><PaymentsPage /></ProtectedRoute>} />
        <Route path="discounts" element={<ProtectedRoute permission="discounts.view"><DiscountsPage /></ProtectedRoute>} />
        <Route path="reports" element={<ProtectedRoute permission="reports.view"><ReportsPage /></ProtectedRoute>} />
        <Route path="notifications" element={<NotificationsPage />} />
        <Route path="users" element={<ProtectedRoute permission="users.view"><UsersPage /></ProtectedRoute>} />
        <Route path="rbac" element={<ProtectedRoute permission="roles.view"><RbacPage /></ProtectedRoute>} />
        <Route path="audit" element={<ProtectedRoute permission="audit.view"><AuditLogsPage /></ProtectedRoute>} />
        <Route path="settings" element={<ProtectedRoute permission="settings.manage"><SettingsPage /></ProtectedRoute>} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
