import { useState } from 'react'
import api, { errorMessage } from '../api'
import { useAuth } from '../context/AuthContext'
import { ErrorBox, Spinner, useFetch } from '../components/ui'

const fmt = (iso) => new Date(iso + 'Z').toLocaleString()

export default function Profile() {
  const { user, setUser, authenticate } = useAuth()
  const history = useFetch('/users/me/history')
  const [profile, setProfile] = useState({ full_name: user.full_name, email: user.email })
  const [pw, setPw] = useState({ current_password: '', new_password: '' })
  const [msg, setMsg] = useState({ profile: '', password: '' })
  const [err, setErr] = useState({ profile: '', password: '' })

  const saveProfile = async (e) => {
    e.preventDefault()
    setErr((x) => ({ ...x, profile: '' })); setMsg((x) => ({ ...x, profile: '' }))
    try {
      setUser((await api.patch('/users/me', profile)).data)
      setMsg((x) => ({ ...x, profile: 'Profile updated.' }))
      history.reload()
    } catch (e2) { setErr((x) => ({ ...x, profile: errorMessage(e2) })) }
  }

  const savePassword = async (e) => {
    e.preventDefault()
    setErr((x) => ({ ...x, password: '' })); setMsg((x) => ({ ...x, password: '' }))
    try {
      authenticate((await api.post('/users/me/password', pw)).data) // new token; other sessions are signed out
      setPw({ current_password: '', new_password: '' })
      setMsg((x) => ({ ...x, password: 'Password changed. Other devices were signed out.' }))
    } catch (e2) { setErr((x) => ({ ...x, password: errorMessage(e2) })) }
  }

  const logoutAll = async () => {
    try { await api.post('/auth/logout-all') } finally { window.dispatchEvent(new Event('cw-unauthorized')) }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h1 className="text-2xl font-bold">Profile</h1>

      <form onSubmit={saveProfile} className="card space-y-4 p-5">
        <h2 className="font-semibold">Account details</h2>
        <ErrorBox message={err.profile} />
        {msg.profile && <p className="text-sm text-brand-ink">{msg.profile}</p>}
        <div><label className="label">Username</label><input className="input opacity-70" value={user.username} disabled /></div>
        <div><label className="label" htmlFor="pf-name">Full name</label>
          <input id="pf-name" className="input" required value={profile.full_name} onChange={(e) => setProfile({ ...profile, full_name: e.target.value })} /></div>
        <div><label className="label" htmlFor="pf-email">Email</label>
          <input id="pf-email" type="email" className="input" required value={profile.email} onChange={(e) => setProfile({ ...profile, email: e.target.value })} /></div>
        <button className="btn-primary">Save changes</button>
      </form>

      <form onSubmit={savePassword} className="card space-y-4 p-5">
        <h2 className="font-semibold">Change password</h2>
        <ErrorBox message={err.password} />
        {msg.password && <p className="text-sm text-brand-ink">{msg.password}</p>}
        <div><label className="label" htmlFor="pw-cur">Current password</label>
          <input id="pw-cur" type="password" autoComplete="current-password" className="input" required value={pw.current_password} onChange={(e) => setPw({ ...pw, current_password: e.target.value })} /></div>
        <div><label className="label" htmlFor="pw-new">New password</label>
          <input id="pw-new" type="password" autoComplete="new-password" className="input" required minLength={8} value={pw.new_password} onChange={(e) => setPw({ ...pw, new_password: e.target.value })} /></div>
        <button className="btn-primary">Update password</button>
      </form>

      <section className="card p-5">
        <h2 className="mb-2 font-semibold">Sessions</h2>
        <p className="mb-3 text-sm text-muted">Sign out of every device, including this one.</p>
        <button className="btn-secondary" onClick={logoutAll}>Sign out everywhere</button>
      </section>

      <section className="card p-5">
        <h2 className="mb-3 font-semibold">Learning history</h2>
        {history.loading ? <Spinner /> : history.data?.length === 0 ? <p className="text-sm text-muted">No activity yet.</p> : (
          <ul className="space-y-2 text-sm">
            {history.data?.map((a) => (
              <li key={a.id} className="flex justify-between gap-3"><span>{a.description}</span><span className="shrink-0 text-xs text-muted">{fmt(a.created_at)}</span></li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}
