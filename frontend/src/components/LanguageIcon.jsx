import { Braces, Code2, Coffee, Cpu, Hash, Server, Terminal } from 'lucide-react'

const ART = { java: 'java', python: 'python', cpp: 'cpp', csharp: 'csharp', javascript: 'javascript', php: 'php' }
const FALLBACK = { coffee: Coffee, python: Terminal, cpu: Cpu, hash: Hash, braces: Braces, server: Server, code: Code2 }

/** Language logo tile. Uses the artwork in /public/brand when the slug is known, else a lucide icon. */
export default function LanguageIcon({ lang, size = 48 }) {
  const key = ART[(lang.slug || lang.name || '').toLowerCase()]
  if (key) {
    return (
      <img src={`/brand/lang-${key}.png`} alt={`${lang.name} logo`} width={size} height={size} loading="lazy"
        style={{ width: size, height: size }} className="shrink-0 rounded-xl border border-line object-cover" />
    )
  }
  const Icon = FALLBACK[lang.icon] || Code2
  return (
    <span style={{ width: size, height: size }} className="flex shrink-0 items-center justify-center rounded-xl bg-brand/15 text-brand-ink">
      <Icon size={size / 2} />
    </span>
  )
}
