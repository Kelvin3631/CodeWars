import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { errorMessage } from '../api'
import { useAuth } from '../context/AuthContext'
import Logo from '../components/Logo'
import { ErrorBox } from '../components/ui'

const fields = [
  ['full_name', 'Full name', 'text', 'name'],
  ['username', 'Username', 'text', 'username'],
  ['email', 'Email address', 'email', 'email'],
  ['password', 'Password', 'password', 'new-password'],
  ['confirm_password', 'Confirm password', 'password', 'new-password'],
]

export default function Register() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ full_name: '', username: '', email: '', password: '', confirm_password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (e) => {
    e.preventDefault()
    if (form.password !== form.confirm_password) return setError('Passwords do not match')
    setBusy(true); setError('')
    try {
      await register(form)
      navigate('/dashboard')
    } catch (err) {
      setError(errorMessage(err))
    } finally { setBusy(false) }
  }

  return (
    <div className="flex min-h-screen items-center justify-center p-4">
      <form onSubmit={submit} className="card w-full max-w-md space-y-4 p-6">
        <Logo />
        <h1 className="text-xl font-semibold">Create your account</h1>
        <ErrorBox message={error} />
        {fields.map(([key, label, type, ac]) => (
          <div key={key}>
            <label className="label" htmlFor={key}>{label}</label>
            <input id={key} type={type} autoComplete={ac} required className="input" value={form[key]}
              onChange={(e) => setForm({ ...form, [key]: e.target.value })} />
          </div>
        ))}
        <p className="text-xs text-muted">Password: at least 8 characters with letters and numbers.</p>
        <button className="btn-primary w-full" disabled={busy}>{busy ? 'Creating account…' : 'Sign up'}</button>
        <p className="text-center text-sm text-muted">Already registered? <Link className="text-brand-ink" to="/login">Log in</Link></p>
      </form>
    </div>
  )
}
