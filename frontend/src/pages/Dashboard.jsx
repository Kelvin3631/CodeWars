import { CheckCircle2, Flame, Layers, Trophy } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { ErrorBox, ProgressBar, Spinner, useFetch } from '../components/ui'
import LanguageCard from '../components/LanguageCard'

const fmt = (iso) => new Date(iso + 'Z').toLocaleString()

function Stat({ icon: Icon, label, value }) {
  return (
    <div className="card card-hover flex items-center gap-3 p-4">
      <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-brand/15 text-brand-ink"><Icon size={20} /></span>
      <div><div className="text-2xl font-semibold leading-none">{value}</div><div className="mt-1 text-xs text-muted">{label}</div></div>
    </div>
  )
}

export default function Dashboard() {
  const { user } = useAuth()
  const { data, loading, error } = useFetch('/progress')
  if (loading) return <Spinner />
  if (error) return <ErrorBox message={error} />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Welcome back, {user.full_name.split(' ')[0]}</h1>
        <p className="text-sm text-muted">Here is where your learning stands.</p>
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <Stat icon={Layers} label="Languages enrolled" value={data.enrolled_languages} />
        <Stat icon={Flame} label="Courses in progress" value={data.courses_in_progress} />
        <Stat icon={CheckCircle2} label="Courses completed" value={data.completed_courses} />
        <Stat icon={Trophy} label="Challenges completed" value={data.challenges_completed} />
      </div>

      <div className="card p-4">
        <div className="mb-2 flex justify-between text-sm"><span className="font-medium">Overall progress</span><span>{data.overall_progress}%</span></div>
        <ProgressBar value={data.overall_progress} />
      </div>

      <section>
        <h2 className="mb-3 text-lg font-semibold">Your languages</h2>
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {data.languages.map((l) => <LanguageCard key={l.id} lang={l} />)}
        </div>
      </section>


    </div>
  )
}
