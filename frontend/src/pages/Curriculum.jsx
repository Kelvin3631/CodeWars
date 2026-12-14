import { Link, useParams } from 'react-router-dom'
import LanguageIcon from '../components/LanguageIcon'
import { CheckCircle2, Circle, CircleDot, Lock } from 'lucide-react'
import api from '../api'
import { ErrorBox, ProgressBar, Spinner, useFetch } from '../components/ui'
import { useEffect, useState } from 'react'

const STATUS_ICON = {
  completed: <CheckCircle2 size={18} className="text-brand-ink" />,
  in_progress: <CircleDot size={18} className="text-brand-neon" />,
  available: <Circle size={18} className="text-muted" />,
  locked: <Lock size={16} className="text-muted" />,
}

export default function Curriculum() {
  const { languageId } = useParams()
  const lang = useFetch(`/languages/${languageId}`)
  const list = useFetch(`/courses?language_id=${languageId}`)
  const [courses, setCourses] = useState([])
  const [loadError, setLoadError] = useState('')

  useEffect(() => {
    if (!list.data) return
    Promise.all(list.data.map((c) => api.get(`/courses/${c.id}`).then((r) => r.data)))
      .then(setCourses)
      .catch(() => setLoadError('Could not load the curriculum.'))
  }, [list.data])

  if (lang.loading || list.loading) return <Spinner />
  if (lang.error || list.error) return <ErrorBox message={lang.error || list.error} />
  if (loadError) return <ErrorBox message={loadError} />

  return (
    <div className="space-y-6">
      <div>
        <div className="flex items-center gap-3"><LanguageIcon lang={lang.data} size={52} /><h1 className="text-2xl font-bold">{lang.data.name} curriculum</h1></div>
        <p className="text-sm text-muted">{lang.data.description}</p>
        <div className="mt-3 max-w-md">
          <div className="mb-1 flex justify-between text-xs text-muted"><span>Course progress</span><span>{Math.round(lang.data.progress_percentage)}%</span></div>
          <ProgressBar value={lang.data.progress_percentage} />
        </div>
      </div>
      {courses.length === 0 && <Spinner />}
      {courses.map((c) => (
        <section key={c.id} className={`card p-5 ${c.is_locked ? 'opacity-70' : ''}`}>
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="flex items-center gap-2 text-lg font-semibold">{c.is_locked && <Lock size={16} />}{c.title}</h2>
              <p className="text-sm text-muted">{c.description}</p>
            </div>
            <span className="text-sm text-muted">{c.completed_lessons}/{c.total_lessons} lessons · {Math.round(c.progress_percentage)}%</span>
          </div>
          {c.is_locked && <p className="mb-3 text-sm text-amber-600 dark:text-amber-300">Complete the previous level to unlock this one.</p>}
          <ul className="divide-y divide-line">
            {c.lessons.map((l) => {
              const locked = l.status === 'locked'
              const row = (
                <div className="flex items-center gap-3 py-2.5">
                  {STATUS_ICON[l.status]}
                  <span className="w-6 text-sm text-muted">{l.lesson_order}</span>
                  <span className={locked ? 'text-muted' : 'font-medium'}>{l.title}</span>
                  {!l.is_required && <span className="rounded bg-inset px-1.5 text-xs ">optional</span>}
                </div>
              )
              return <li key={l.id}>{locked ? row : <Link to={`/lessons/${l.id}`} className="block rounded transition hover:bg-brand/10">{row}</Link>}</li>
            })}
          </ul>
        </section>
      ))}
    </div>
  )
}
