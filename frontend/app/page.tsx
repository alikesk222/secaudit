'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'

export default function Home() {
  const [url, setUrl] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const router = useRouter()

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    setError('')

    let target = url.trim()
    if (!target) return

    if (!/^https?:\/\//i.test(target)) {
      target = 'https://' + target
    }

    try {
      new URL(target)
    } catch {
      setError('Please enter a valid URL.')
      return
    }

    setLoading(true)
    try {
      const res = await fetch('/api/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: target }),
      })
      if (!res.ok) {
        const data = await res.json().catch(() => ({}))
        throw new Error(data.detail || 'Failed to start scan')
      }
      const data = await res.json()
      router.push(`/results?id=${data.scan_id}`)
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Something went wrong')
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen flex flex-col items-center justify-center px-4 py-20">
      <div className="w-full max-w-2xl text-center">
        <div className="inline-flex items-center gap-2 bg-red-900/20 border border-red-800 rounded-full px-4 py-1.5 text-red-400 text-xs font-medium mb-8">
          <span className="w-1.5 h-1.5 rounded-full bg-red-500 animate-pulse"></span>
          Live Security Scanner
        </div>

        <h1 className="text-4xl sm:text-5xl font-bold tracking-tight mb-4">
          Web Security Audit
        </h1>
        <p className="text-gray-400 text-lg mb-12">
          Enter a URL and get a full security report in 60 seconds — SSL, headers, DNS, open ports & more.
        </p>

        <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-3">
          <input
            type="text"
            value={url}
            onChange={e => setUrl(e.target.value)}
            placeholder="https://example.com"
            className="flex-1 bg-gray-900 border border-gray-700 rounded-xl px-5 py-3.5 text-white placeholder-gray-500 focus:outline-none focus:border-red-500 transition-colors text-sm"
            disabled={loading}
            autoFocus
          />
          <button
            type="submit"
            disabled={loading || !url.trim()}
            className="bg-red-600 hover:bg-red-500 disabled:opacity-40 disabled:cursor-not-allowed text-white font-medium px-8 py-3.5 rounded-xl transition-colors text-sm whitespace-nowrap"
          >
            {loading ? 'Starting…' : 'Scan Now'}
          </button>
        </form>

        {error && (
          <p className="mt-3 text-red-400 text-sm">{error}</p>
        )}

        <div className="mt-16 grid grid-cols-2 sm:grid-cols-5 gap-4 text-center">
          {[
            { icon: '🔒', label: 'SSL / TLS' },
            { icon: '🛡️', label: 'HTTP Headers' },
            { icon: '🌐', label: 'DNS Records' },
            { icon: '🔍', label: 'Open Ports' },
            { icon: '⚠️', label: 'Reputation' },
          ].map(({ icon, label }) => (
            <div key={label} className="bg-gray-900 border border-gray-800 rounded-xl p-4">
              <div className="text-2xl mb-1">{icon}</div>
              <div className="text-xs text-gray-400">{label}</div>
            </div>
          ))}
        </div>
      </div>
    </main>
  )
}
