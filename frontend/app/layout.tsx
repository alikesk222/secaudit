import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'SecAudit — Web Security Scanner',
  description: 'Enter a URL and get a full security report in 60 seconds.',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-gray-950 text-gray-100 antialiased">
        {children}
      </body>
    </html>
  )
}
