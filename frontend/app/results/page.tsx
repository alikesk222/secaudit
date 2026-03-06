'use client'

import { useEffect, useState, Suspense } from 'react'
import { useSearchParams } from 'next/navigation'
import Link from 'next/link'
import ScoreCircle from '@/components/ScoreCircle'
import CheckCard from '@/components/CheckCard'

interface Finding {
  status: 'pass' | 'warn' | 'fail' | 'info'
  message: string
}

interface CheckResult {
  name: string
  score: number
  max_score: number
  findings: Finding[]
}

interface ScanResult {
  scan_id: string
  url: string
  status: 'pending' | 'running' | 'completed' | 'failed'
  score: number
  grade: string
  created_at: string
  completed_at?: string
  checks: Record<string, CheckResult>
  error?: string
}

function ResultsContent() {
  const params = useSearchParams()
  const scanId = params.get('id')
  const [result, setResult] = useState<ScanResult | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!scanId) return

    let attempts = 0
    const MAX = 60

    const poll = async () => {
      try {
        const res = await fetch(`/api/scan/${scanId}`)
        if (!res.ok) throw new Error('Scan not found')
        const data: ScanResult = await res.json()
        setResult(data)

        if (data.status === 'completed' || data.status === 'failed') return
        if (++attempts >= MAX) { setError('Scan timed out'); return }
        setTimeout(poll, 2000)
      } catch (e: unknown) {
        setError(e instanceof Error ? e.message : 'Failed to fetch results')
      }
    }

    poll()
  }, [scanId])

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="text-center">
          <p className="text-red-400 mb-4">{error}</p>
          <Link href="/" className="text-sm text-gray-400 hover:text-white underline">
            ← Back to scanner
          </Link>
        </div>
      </div>
    )
  }

  if (!result || result.status === 'pending' || result.status === 'running') {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="text-center">
          <div className="w-12 h-12 border-2 border-red-500 border-t-transparent rounded-full animate-spin mx-auto mb-6" />
          <p className="text-gray-300 font-medium mb-1">Scanning in progress…</p>
          <p className="text-gray-500 text-sm">
            {result ? `Checking ${result.url}` : 'Loading…'}
          </p>
        </div>
      </div>
    )
  }

  if (result.status === 'failed') {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="text-center">
          <p className="text-red-400 mb-2">Scan failed</p>
          <p className="text-gray-500 text-sm mb-4">{result.error}</p>
          <Link href="/" className="text-sm text-gray-400 hover:text-white underline">← Try another URL</Link>
        </div>
      </div>
    )
  }

  const checkOrder = ['SSL / TLS', 'HTTP Security Headers', 'DNS Records', 'Open Ports', 'Reputation']
  const checks = checkOrder
    .map(name => Object.values(result.checks).find(c => c.name === name))
    .filter(Boolean) as CheckResult[]

  const remaining = Object.values(result.checks).filter(
    c => !checkOrder.includes(c.name)
  )

  return (
    <main className="max-w-4xl mx-auto px-4 py-12">
      <Link href="/" className="text-sm text-gray-500 hover:text-white mb-8 inline-block">
        ← New scan
      </Link>

      <div className="bg-gray-900 border border-gray-800 rounded-2xl p-8 mb-8 flex flex-col sm:flex-row items-center gap-8">
        <ScoreCircle score={result.score} grade={result.grade} />
        <div>
          <h1 className="text-xl font-bold mb-1 break-all">{result.url}</h1>
          <p className="text-gray-400 text-sm mb-4">
            Scanned at {new Date(result.completed_at ?? result.created_at).toLocaleString()}
          </p>
          <a
            href={`/api/scan/${result.scan_id}/pdf`}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 bg-red-600 hover:bg-red-500 text-white text-sm font-medium px-5 py-2.5 rounded-lg transition-colors"
          >
            Download PDF Report
          </a>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        {[...checks, ...remaining].map(check => (
          <CheckCard key={check.name} result={check} />
        ))}
      </div>
    </main>
  )
}

export default function ResultsPage() {
  return (
    <Suspense fallback={
      <div className="min-h-screen flex items-center justify-center">
        <div className="w-8 h-8 border-2 border-red-500 border-t-transparent rounded-full animate-spin" />
      </div>
    }>
      <ResultsContent />
    </Suspense>
  )
}
