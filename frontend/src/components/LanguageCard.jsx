import { Link } from 'react-router-dom'
import { ProgressBar } from './ui'
import LanguageIcon from './LanguageIcon'
import { isAvailable, useRuntimes } from '../hooks/useRuntimes'

export default function LanguageCard({ lang }) {
  const started = lang.progress_percentage > 0
  const { runtimes } = useRuntimes()
  const available = isAvailable(runtimes, lang.slug)
  return (
    <div className="card flex flex-col p-5">
      <div className="mb-3 flex items-center gap-3">
        <LanguageIcon lang={lang} size={56} />
        <div>
          <h3 className="font-semibold">{lang.name}</h3>
          <span className="text-xs text-muted">{lang.difficulty}</span>
        </div>
        {!available && (
          <span className="ml-auto rounded-full border border-amber-500/40 bg-amber-500/10 px-2 py-0.5 text-xs text-amber-700 dark:text-amber-300"
            title="The code runner for this language is not set up on this server yet. You can read lessons, but not run code.">
            Runner offline
          </span>
        )}
      </div>
      <p className="mb-4 flex-1 text-sm text-muted">{lang.description}</p>
      <div className="mb-1 flex justify-between text-xs text-muted">
        <span>{lang.completed_lessons}/{lang.total_lessons} lessons</span>
        <span>{Math.round(lang.progress_percentage)}%</span>
      </div>
      <ProgressBar value={lang.progress_percentage} className="mb-4" />
      <Link to={`/languages/${lang.id}`} className="btn-primary">
        {lang.completed ? 'Review course' : started ? 'Continue Learning' : 'Start Learning'}
      </Link>
    </div>
  )
}
