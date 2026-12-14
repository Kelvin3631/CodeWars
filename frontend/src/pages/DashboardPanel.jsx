import { Link, useLocation } from 'react-router-dom'
import { Award, Clock3, Sparkles } from 'lucide-react'
import { ErrorBox, Spinner, useFetch } from '../components/ui'

const fmt = (iso) => new Date(iso.endsWith('Z') ? iso : `${iso}Z`).toLocaleString()

const panels = {
  '/history': { title: 'History', description: 'Review your recently completed lessons and passed exercises.', icon: Clock3 },
  '/certificates': { title: 'Certificate of Completion', description: 'Track the certificates you have earned by completing every level of a language.', icon: Award },
  '/recommendations': { title: 'Recommendations', description: 'Continue learning with lessons selected from your progress.', icon: Sparkles },
}

export default function DashboardPanel() {
  const { pathname } = useLocation()
  const panel = panels[pathname]
  const { data, loading, error } = useFetch('/progress')

  if (loading) return <Spinner />
  if (error) return <ErrorBox message={error} />

  const Icon = panel.icon
  return (
    <div className="mx-auto max-w-5xl space-y-5">
      <div className="flex items-start gap-3">
        <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-brand/15 text-brand-ink"><Icon size={22} /></span>
        <div><h1 className="text-2xl font-bold">{panel.title}</h1><p className="mt-1 text-sm text-muted">{panel.description}</p></div>
      </div>

      {pathname === '/history' && (
        <section className="card p-5">
          {data.recent_activity.length === 0 ? <p className="text-sm text-muted">Nothing yet. Open a lesson to begin.</p> : (
            <ul className="divide-y divide-line/70">
              {data.recent_activity.map((item, index) => (
                <li key={`${item.created_at}-${index}`} className="flex flex-col gap-1 py-4 first:pt-0 last:pb-0 sm:flex-row sm:items-center sm:justify-between sm:gap-4">
                  <span className="text-sm">{item.description}</span><time className="shrink-0 text-xs text-muted">{fmt(item.created_at)}</time>
                </li>
              ))}
            </ul>
          )}
        </section>
      )}

      {pathname === '/certificates' && (
        <section className="card p-5">
          {data.certificates.length === 0 ? <p className="text-sm text-muted">Complete every level of a language to qualify for a certificate.</p> : (
            <div className="grid gap-3 sm:grid-cols-2">
              {data.certificates.map((certificate) => (
                <article key={certificate.id} className="rounded-xl border border-line bg-inset/50 p-4">
                  <div className="flex items-center gap-2 font-semibold"><Award size={18} className="text-brand-ink" />{certificate.language}</div>
                  <p className="mt-2 text-xs text-muted">{certificate.certificate_number}</p>
                </article>
              ))}
            </div>
          )}
        </section>
      )}

      {pathname === '/recommendations' && (
        <section className="card p-5">
          {data.recommended.length === 0 ? <p className="text-sm text-muted">You’re all caught up. Keep learning to unlock more recommendations.</p> : (
            <div className="grid gap-3 md:grid-cols-2">
              {data.recommended.map((item) => (
                <Link key={item.lesson_id} to={`/lessons/${item.lesson_id}`} className="flex items-center justify-between gap-3 rounded-xl border border-line bg-inset/50 p-4 transition hover:border-brand/60">
                  <div className="min-w-0"><div className="font-medium">{item.title}</div><div className="mt-1 text-xs capitalize text-muted">{item.language} · {item.level}</div></div>
                  <span className="shrink-0 text-sm text-brand-ink">Continue →</span>
                </Link>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  )
}
