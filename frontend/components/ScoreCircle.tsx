interface Props {
  score: number
  grade: string
}

const gradeColor: Record<string, string> = {
  A: '#22c55e',
  B: '#84cc16',
  C: '#eab308',
  D: '#f97316',
  F: '#ef4444',
}

export default function ScoreCircle({ score, grade }: Props) {
  const color = gradeColor[grade] ?? '#6b7280'
  const radius = 52
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (score / 100) * circumference

  return (
    <div className="flex flex-col items-center gap-3">
      <svg width="128" height="128" viewBox="0 0 128 128">
        <circle cx="64" cy="64" r={radius} fill="none" stroke="#1f2937" strokeWidth="12" />
        <circle
          cx="64"
          cy="64"
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth="12"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          transform="rotate(-90 64 64)"
          style={{ transition: 'stroke-dashoffset 1s ease' }}
        />
        <text x="64" y="60" textAnchor="middle" dominantBaseline="middle" fill="white" fontSize="28" fontWeight="bold">
          {grade}
        </text>
        <text x="64" y="82" textAnchor="middle" dominantBaseline="middle" fill="#9ca3af" fontSize="13">
          {score}/100
        </text>
      </svg>
      <p className="text-sm text-gray-400">Security Score</p>
    </div>
  )
}
