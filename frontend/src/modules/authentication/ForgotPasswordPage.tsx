import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '@/services/api'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage } from '@/utils/format'

export function ForgotPasswordPage() {
  const { showToast } = useToast()
  const [email, setEmail] = useState('')
  const [token, setToken] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [step, setStep] = useState<'request' | 'reset'>('request')

  const handleRequest = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      const res = await api.post('/auth/forgot-password/', { email })
      if (res.data.reset_token) setToken(res.data.reset_token)
      showToast('Password reset token generated.')
      setStep('reset')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  const handleReset = async (e: React.FormEvent) => {
    e.preventDefault()
    try {
      await api.post('/auth/password-reset/', {
        token,
        new_password: newPassword,
        confirm_password: confirmPassword,
      })
      showToast('Password reset successfully. You can now sign in.')
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-100 p-4">
      <div className="w-full max-w-md card p-6 sm:p-8 shadow-sm">
        <h1 className="text-base font-semibold text-slate-900 mb-1">Reset Password</h1>
        <p className="text-xs text-slate-500 mb-5">
          {step === 'request' ? 'Request a reset token for your email.' : 'Enter your token and new password.'}
        </p>

        {step === 'request' ? (
          <form onSubmit={handleRequest} className="space-y-4">
            <div>
              <label className="label">Email address</label>
              <input type="email" required className="input" value={email} onChange={(e) => setEmail(e.target.value)} />
            </div>
            <button type="submit" className="btn-primary w-full">Request Reset Token</button>
          </form>
        ) : (
          <form onSubmit={handleReset} className="space-y-3">
            <div>
              <label className="label">Reset Token</label>
              <input required className="input font-mono text-xs" value={token} onChange={(e) => setToken(e.target.value)} />
            </div>
            <div>
              <label className="label">New Password</label>
              <input type="password" required minLength={8} className="input" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
            </div>
            <div>
              <label className="label">Confirm Password</label>
              <input type="password" required minLength={8} className="input" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} />
            </div>
            <button type="submit" className="btn-primary w-full">Reset Password</button>
          </form>
        )}

        <div className="mt-4 text-center">
          <Link to="/login" className="text-xs text-slate-600 hover:underline">Back to Sign In</Link>
        </div>
      </div>
    </div>
  )
}
