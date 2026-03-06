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

interface Props {
  result: CheckResult
}

const statusIcon: Record<string, string> = {
  pass: '✓',
  warn: '⚠',
  fail: '✗',
  info: 'ℹ',
}

const statusColor: Record<string, string> = {
  pass: 'text-green-400',
  warn: 'text-yellow-400',
  fail: 'text-red-400',
  info: 'text-blue-400',
}

export default function CheckCard({ result }: Props) {
  const pct = result.max_score > 0 ? Math.round((result.score / result.max_score) * 100) : 0
  const barColor = pct >= 70 ? 'bg-green-500' : pct >= 40 ? 'bg-yellow-500' : 'bg-red-500'

  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-semibold text-sm">{result.name}</h3>
        <span className="text-xs text-gray-400">{result.score}/{result.max_score}</span>
      </div>

      <div className="h-1.5 bg-gray-800 rounded-full mb-4 overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-700 ${barColor}`}
          style={{ width: `${pct}%` }}
        />
      </div>

      <ul className="space-y-1.5">
        {result.findings.map((f, i) => (
          <li key={i} className="flex items-start gap-2 text-xs">
            <span className={`mt-0.5 font-bold ${statusColor[f.status] ?? 'text-gray-400'}`}>
              {statusIcon[f.status] ?? '·'}
            </span>
            <span className="text-gray-300">{f.message}</span>
          </li>
        ))}
      </ul>
    </div>
  )
}
