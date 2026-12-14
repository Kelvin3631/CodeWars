import { Link } from 'react-router-dom'
import { Award, Code2, ShieldCheck, Terminal } from 'lucide-react'
import Logo from '../components/Logo'
import { useAuth } from '../context/AuthContext'

const features = [
  { icon: Terminal, title: 'Write real code', text: 'Every lesson has an in-browser editor. Run your program and see the output instantly.' },
  { icon: ShieldCheck, title: 'Graded by test cases', text: 'Submit your solution and it runs against hidden tests in an isolated sandbox.' },
  { icon: Code2, title: 'Six languages', text: 'Java, Python, C++, C#, JavaScript and PHP, each with beginner to advanced paths.' },
  { icon: Award, title: 'Earn a certificate', text: 'Finish a language course to qualify for a verifiable certificate of completion.' },
]

export default function Landing() {
  const { user } = useAuth()
  return (
    <div className="min-h-screen">
      <header className="mx-auto flex max-w-6xl items-center justify-between p-4">
        <Logo />
        <div className="flex gap-2">
          {user ? (
            <Link to="/dashboard" className="btn-primary">Go to dashboard</Link>
          ) : (
            <>
              <Link to="/login" className="btn-secondary">Log in</Link>
              <Link to="/register" className="btn-primary">Sign up</Link>
            </>
          )}
        </div>
      </header>
      <section className="mx-auto max-w-4xl px-4 py-12 text-center sm:py-20">
        <div className="mx-auto mb-8 w-fit rounded-3xl bg-[#0A0810] px-6 py-4 ring-1 ring-line">
          <img src="/brand/logo-full.png" alt="Code Wars" className="mx-auto h-40 w-auto sm:h-52" />
        </div>
        <span className="mb-5 inline-flex items-center gap-2 rounded-full border border-line bg-panel/70 px-3 py-1 font-mono text-xs text-brand-ink">
          <span className="h-1.5 w-1.5 rounded-full bg-success" /> 6 languages · 162 lessons · graded by real tests
        </span>
        <h1 className="text-4xl font-bold tracking-tight sm:text-6xl">
          Master the Code.{' '}
          <span className="bg-gradient-to-r from-brand-ink via-brand-neon to-brand bg-clip-text text-transparent">Conquer the Challenge.</span>
        </h1>
        <p className="mx-auto mt-5 max-w-2xl text-lg text-muted">
          Don’t just read about programming. Write it, run it, debug it and prove it — one lesson at a time.
        </p>
        <div className="mt-8 flex justify-center gap-3">
          <Link to={user ? '/languages' : '/register'} className="btn-primary !px-6 !py-3">Start coding</Link>
        </div>
        <div className="code-surface mx-auto mt-12 max-w-xl overflow-hidden text-left shadow-glow-sm" aria-hidden="true">
          <div className="flex items-center gap-1.5 border-b border-line px-3 py-2">
            <span className="h-2.5 w-2.5 rounded-full bg-danger/80" /><span className="h-2.5 w-2.5 rounded-full bg-amber-400/80" /><span className="h-2.5 w-2.5 rounded-full bg-success/80" />
            <span className="ml-2 text-xs text-muted">main.py</span>
          </div>
          <pre className="p-4 text-sm leading-relaxed"><span className="text-pink-400">def</span> <span className="text-sky-300">solve</span>(n):{'\n'}    <span className="text-pink-400">return</span> n * <span className="text-amber-300">2</span>{'\n\n'}<span className="text-slate-500">$ run</span>{'\n'}<span className="text-success">✓ 5/5 tests passed</span></pre>
        </div>
      </section>
      <section className="mx-auto grid max-w-6xl gap-4 px-4 pb-20 sm:grid-cols-2 lg:grid-cols-4">
        {features.map(({ icon: Icon, title, text }) => (
          <div key={title} className="card card-hover p-5">
            <span className="mb-3 flex h-10 w-10 items-center justify-center rounded-lg bg-brand/15 text-brand-ink"><Icon size={20} /></span>
            <h3 className="mb-1 font-semibold">{title}</h3>
            <p className="text-sm text-muted">{text}</p>
          </div>
        ))}
      </section>
    </div>
  )
}
