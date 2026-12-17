import React from 'react'
import { AlertTriangle, RefreshCw } from 'lucide-react'

interface State {
  hasError: boolean
  error: Error | null
  componentStack: string
}

export class ErrorBoundary extends React.Component<{ children: React.ReactNode }, State> {
  state: State = { hasError: false, error: null, componentStack: '' }

  static getDerivedStateFromError(error: Error): Partial<State> {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    console.error('FashionFlow UI ErrorBoundary caught error:', error, info)
    this.setState({ componentStack: info.componentStack || '' })
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center bg-slate-50 p-6">
          <div className="card max-w-md w-full p-6 text-center space-y-3">
            <AlertTriangle className="h-8 w-8 text-red-600 mx-auto" />
            <h2 className="text-base font-semibold text-slate-900">Something went wrong</h2>
            <p className="text-xs text-slate-600 break-words">
              {this.state.error?.message || 'An unexpected rendering error occurred.'}
            </p>
            <div className="flex justify-center gap-2 pt-2">
              <button
                type="button"
                onClick={() => {
                  localStorage.removeItem('ff_access_token')
                  localStorage.removeItem('ff_refresh_token')
                  window.location.href = '/login'
                }}
                className="btn-secondary text-xs"
              >
                Back to Sign In
              </button>
              <button
                type="button"
                onClick={() => window.location.reload()}
                className="btn-primary text-xs"
              >
                <RefreshCw className="h-3.5 w-3.5" /> Reload Page
              </button>
            </div>
          </div>
        </div>
      )
    }
    return this.props.children
  }
}
