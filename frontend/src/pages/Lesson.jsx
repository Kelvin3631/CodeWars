import { Link, useNavigate, useParams } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import { ArrowLeft, ArrowRight, CheckCircle2 } from 'lucide-react'
import { useState } from 'react'
import api, { errorMessage } from '../api'
import ExercisePanel from '../components/ExercisePanel'
import { ErrorBox, Spinner, useFetch } from '../components/ui'
import { isAvailable, useRuntimes } from '../hooks/useRuntimes'

function Section({ title, children }) {
  return (
    <section className="card p-5">
      <h2 className="mb-3 flex items-center gap-2 font-semibold"><span className="h-4 w-1 rounded-full bg-gradient-to-b from-brand to-brand-neon" />{title}</h2>
      {children}
    </section>
  )
}

const Code = ({ children }) => (
  <pre className="code-surface overflow-x-auto p-3 text-sm">{children}</pre>
)

export default function Lesson() {
  const { lessonId } = useParams()
  const navigate = useNavigate()
  const { data: lesson, loading, error, reload } = useFetch(`/lessons/${lessonId}`)
  const [completeError, setCompleteError] = useState('')
  const { runtimes } = useRuntimes()

  if (loading && !lesson) return <Spinner />
  if (error) return <ErrorBox message={error} />

  const completed = lesson.status === 'completed'

  const complete = async () => {
    setCompleteError('')
    try {
      await api.post(`/lessons/${lesson.id}/complete`)
      reload()
    } catch (e) { setCompleteError(errorMessage(e)) }
  }

  return (
    <div className="mx-auto max-w-4xl space-y-5">
      <div>
        <Link to={`/languages/${lesson.language.id}`} className="mb-2 inline-flex items-center gap-1 text-sm text-muted hover:text-brand-ink">
          <ArrowLeft size={14} /> {lesson.language.name} · {lesson.course_title}
        </Link>
        <div className="flex flex-wrap items-center gap-3">
          <h1 className="text-2xl font-bold">{lesson.lesson_order}. {lesson.title}</h1>
          {completed && <span className="flex items-center gap-1 rounded-full bg-emerald-100 px-3 py-1 text-sm text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300"><CheckCircle2 size={14} /> Completed</span>}
        </div>
      </div>

      {lesson.learning_objectives.length > 0 && (
        <Section title="Learning objectives">
          <ul className="list-disc space-y-1 pl-5 text-sm">{lesson.learning_objectives.map((o) => <li key={o}>{o}</li>)}</ul>
        </Section>
      )}

      <Section title="Lesson">
        <div className="prose-cw text-sm"><ReactMarkdown>{lesson.content}</ReactMarkdown></div>
      </Section>

      {lesson.syntax_example && <Section title="Syntax"><Code>{lesson.syntax_example}</Code></Section>}

      {lesson.code_example && (
        <Section title="Example">
          <Code>{lesson.code_example}</Code>
          {lesson.expected_output && (<><div className="mb-1 mt-3 text-sm font-medium">Expected output</div><Code>{lesson.expected_output}</Code></>)}
          {lesson.code_explanation && <p className="mt-3 text-sm text-muted">{lesson.code_explanation}</p>}
        </Section>
      )}

      <div className="space-y-4">
        <h2 className="text-lg font-semibold">Practice</h2>
        {lesson.exercises.length === 0 && <p className="text-sm text-muted">This lesson has no exercises yet.</p>}
        {lesson.exercises.map((ex) => (
          <ExercisePanel key={ex.id} exercise={ex} monacoLanguage={lesson.language.monaco_language} onSubmitted={reload}
            runnerAvailable={isAvailable(runtimes, lesson.language.slug)} languageName={lesson.language.name} />
        ))}
      </div>

      <ErrorBox message={completeError} />
      <div className="flex flex-wrap items-center justify-between gap-3 pb-8">
        {lesson.prev_lesson_id
          ? <button className="btn-secondary" onClick={() => navigate(`/lessons/${lesson.prev_lesson_id}`)}><ArrowLeft size={16} /> Previous</button>
          : <span />}
        <div className="flex items-center gap-3">
          {!completed && (
            <button className="btn-primary" onClick={complete} disabled={!lesson.can_complete}
              title={lesson.can_complete ? '' : 'Pass the mandatory exercises first'}>
              <CheckCircle2 size={16} /> Mark lesson complete
            </button>
          )}
          {lesson.next_lesson_id
            ? <button className="btn-secondary" onClick={() => navigate(`/lessons/${lesson.next_lesson_id}`)}>Next <ArrowRight size={16} /></button>
            : completed && <Link to={`/languages/${lesson.language.id}`} className="btn-secondary">Back to curriculum</Link>}
        </div>
      </div>
      {!completed && !lesson.can_complete && <p className="pb-6 text-center text-xs text-muted">Pass every mandatory exercise to finish this lesson and unlock the next one.</p>}
    </div>
  )
}
