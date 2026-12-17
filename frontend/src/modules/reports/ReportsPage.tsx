import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Download, FileSpreadsheet, FileText } from 'lucide-react'
import { api } from '@/services/api'
import { PageHeader } from '@/components/ui/PageHeader'
import { PermissionGate } from '@/components/ui/PermissionGate'
import { useToast } from '@/context/ToastContext'
import { extractErrorMessage } from '@/utils/format'

export function ReportsPage() {
  const { showToast } = useToast()
  const [downloading, setDownloading] = useState('')

  const { data: reports = [] } = useQuery({
    queryKey: ['reports-list'],
    queryFn: async () => (await api.get('/reports/')).data,
  })

  const downloadReport = async (type: string, fmt: 'csv' | 'xlsx' | 'pdf') => {
    setDownloading(`${type}-${fmt}`)
    try {
      const res = await api.get(`/reports/export/${type}/`, {
        params: { export_format: fmt },
        responseType: 'blob',
      })
      const url = URL.createObjectURL(res.data)
      const a = document.createElement('a')
      a.href = url
      a.download = `fashionflow_${type}.${fmt}`
      a.click()
      URL.revokeObjectURL(url)
      showToast(`Downloaded ${type} report (${fmt.toUpperCase()}).`)
    } catch (err) {
      showToast(extractErrorMessage(err), 'error')
    } finally {
      setDownloading('')
    }
  }

  return (
    <div className="space-y-5">
      <PageHeader title="Reports & Exports" subtitle="Download live database reports in CSV, Excel (XLSX), and PDF formats." />

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {reports.map((r: any) => (
          <div key={r.type} className="card p-5 flex flex-col justify-between gap-4">
            <div>
              <h3 className="text-sm font-semibold text-slate-900">{r.title}</h3>
              <p className="mt-1 text-[11px] text-slate-500">
                Columns: {r.columns.join(', ')}
              </p>
            </div>
            <PermissionGate permission="reports.export">
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  disabled={downloading === `${r.type}-csv`}
                  onClick={() => downloadReport(r.type, 'csv')}
                  className="btn-secondary text-xs py-1.5 px-2.5"
                >
                  <Download className="h-3.5 w-3.5" /> CSV
                </button>
                <button
                  type="button"
                  disabled={downloading === `${r.type}-xlsx`}
                  onClick={() => downloadReport(r.type, 'xlsx')}
                  className="btn-secondary text-xs py-1.5 px-2.5"
                >
                  <FileSpreadsheet className="h-3.5 w-3.5" /> Excel
                </button>
                <button
                  type="button"
                  disabled={downloading === `${r.type}-pdf`}
                  onClick={() => downloadReport(r.type, 'pdf')}
                  className="btn-primary text-xs py-1.5 px-2.5"
                >
                  <FileText className="h-3.5 w-3.5" /> PDF
                </button>
              </div>
            </PermissionGate>
          </div>
        ))}
      </div>
    </div>
  )
}
