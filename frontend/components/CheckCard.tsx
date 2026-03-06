interface CheckResult {
  name: string
  status: 'pass' | 'warn' | 'fail'
  score: number
  summary: string
  details: string[]
}

interface Props {
  result: CheckResult
}

const statusIcon = { pass: '✓', warn: '⚠', fail: '✗' }
const statusColor = { pass: 'text-green-400', warn: 'text-yellow-400', fail: 'text-red-400' }
const barColor = { pass: 'bg-green-500', warn: 'bg-yellow-500', fail: 'bg-red-500' }

export default function CheckCard({ result }: Props) {
  return (
    <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
      <div className="flex items-center justify-between mb-2">
        <h3 className="font-semibold text-sm">{result.name}</h3>
        <span className={`text-sm font-bold ${statusColor[result.status] ?? 'text-gray-400'}`}>
          {statusIcon[result.status] ?? '·'}
        </span>
      </div>

      <div className="h-1.5 bg-gray-800 rounded-full mb-3 overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-700 ${barColor[result.status] ?? 'bg-gray-500'}`}
          style={{ width: `${result.score}%` }}
        />
      </div>

      <p className="text-xs text-gray-400 mb-3">{result.summary}</p>

      <ul className="space-y-1">
        {result.details.map((d, i) => (
          <li key={i} className="text-xs text-gray-500 flex items-start gap-1.5">
            <span className="mt-0.5 text-gray-600">·</span>
            <span>{d}</span>
          </li>
        ))}
      </ul>
    </div>
  )
}
