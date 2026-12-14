import { ErrorBox, Spinner, useFetch } from '../components/ui'
import LanguageCard from '../components/LanguageCard'

export default function Languages() {
  const { data, loading, error } = useFetch('/languages')
  if (loading) return <Spinner />
  if (error) return <ErrorBox message={error} />
  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-2xl font-bold">Choose a language</h1>
        <p className="text-sm text-muted">Each language has beginner, intermediate and advanced levels.</p>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {data.map((l) => <LanguageCard key={l.id} lang={l} />)}
      </div>
    </div>
  )
}
