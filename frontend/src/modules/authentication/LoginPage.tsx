import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '@/context/AuthContext'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage } from '@/utils/format'

const DEMO_ACCOUNTS = [
  { label: 'Super Admin', email: 'admin@fashionflow.local', pass: 'Admin@123' },
  { label: 'Inventory Mgr', email: 'inventory@fashionflow.local', pass: 'Fashion@123' },
  { label: 'Product Mgr', email: 'product@fashionflow.local', pass: 'Fashion@123' },
  { label: 'Warehouse Mgr', email: 'warehouse@fashionflow.local', pass: 'Fashion@123' },
  { label: 'Finance Mgr', email: 'finance@fashionflow.local', pass: 'Fashion@123' },
  { label: 'Customer', email: 'customer@fashionflow.local', pass: 'Fashion@123' },
]

export function LoginPage() {
  const { login } = useAuth()
  const { showToast } = useToast()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setSubmitting(true)
    try {
      await login(email.trim(), password)
      showToast('Signed in successfully.')
      navigate('/', { replace: true })
    } catch (err) {
      setError(extractErrorMessage(err, 'Invalid email or password.'))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-100 p-4">
      <div className="w-full max-w-md card p-6 sm:p-8 shadow-sm">
        <div className="mb-6 flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-md bg-slate-900 text-white text-sm font-bold">
            FF
          </div>
          <div>
            <h1 className="text-lg font-semibold text-slate-900">FashionFlow</h1>
            <p className="text-xs text-slate-500">Clothing Business Management Platform</p>
          </div>
        </div>

        <h2 className="text-base font-semibold text-slate-900">Sign in to your account</h2>
        <p className="mt-1 text-xs text-slate-500 mb-5">Enter your credentials to access your workspace.</p>

        {error && (
          <div className="mb-4 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-700">
            {typeof error === 'string' ? error : JSON.stringify(error)}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="label" htmlFor="login-email">Email address</label>
            <input
              id="login-email"
              type="email"
              required
              className="input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="name@company.com"
            />
          </div>
          <div>
            <div className="flex items-center justify-between mb-1">
              <label className="label mb-0" htmlFor="login-password">Password</label>
              <Link to="/forgot-password" className="text-xs text-blue-600 hover:underline">
                Forgot password?
              </Link>
            </div>
            <input
              id="login-password"
              type="password"
              required
              className="input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter password"
            />
          </div>
          <button type="submit" disabled={submitting} className="btn-primary w-full">
            {submitting ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div className="mt-5 text-center text-xs text-slate-500">
          New customer?{' '}
          <Link to="/register" className="font-medium text-slate-900 hover:underline">
            Create an account
          </Link>
        </div>

        <div className="mt-6 border-t border-slate-200 pt-4">
          <p className="text-[11px] font-medium text-slate-500 mb-2">Development quick-fill accounts:</p>
          <div className="grid grid-cols-2 gap-1.5">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                type="button"
                onClick={() => {
                  setEmail(acc.email)
                  setPassword(acc.pass)
                }}
                className="rounded border border-slate-200 bg-slate-50 px-2 py-1.5 text-left text-[11px] text-slate-700 hover:bg-slate-100"
              >
                <span className="font-medium block">{acc.label}</span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
