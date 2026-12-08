import { useState, type FormEvent } from 'react';
import { session } from '../../services/session';
import { useAuth } from './AuthContext';

export function AuthPage() {
  const [register, setRegister] = useState(location.pathname === '/register');
  const [email, setEmail] = useState(''); const [name, setName] = useState(''); const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false); const [error, setError] = useState(''); const [notice, setNotice] = useState('');
  const auth = useAuth();
  async function submit(event: FormEvent) {
    event.preventDefault(); if (busy) return; setBusy(true); setError(''); setNotice('');
    try {
      if (register) { await session.register(email, name, password); setRegister(false); setPassword(''); setNotice('Account created. Sign in to send your first request.'); history.replaceState({}, '', '/login'); }
      else { await session.login(email, password); setPassword(''); }
    } catch (error) { setError(error instanceof Error ? error.message : 'Sign in failed. Try again.'); }
    finally { setBusy(false); }
  }
  return <main id="main" className="auth-page"><a className="brand" href="/login">Desk <span className="muted">Customer Support</span></a>
    <section className="card auth-card"><p className="eyebrow">YOUR SUPPORT WORKSPACE</p><h1>{register ? 'Create your account' : 'Welcome back'}</h1>
      <p className="muted">{register ? 'Send requests and follow their progress in one place.' : 'Sign in to continue to your workspace.'}</p>
      {(error || auth.notice) && <p className="error" role="alert">{error || auth.notice}</p>}{notice && <p role="status" className="notice">{notice}</p>}
      <form onSubmit={submit} className="auth-form"><fieldset disabled={busy}>
        {register && <><label htmlFor="display_name">Your name</label><input id="display_name" name="display_name" autoComplete="name" maxLength={80} required value={name} onChange={e => setName(e.target.value)} /></>}
        <label htmlFor="email">Email address</label><input id="email" name="email" type="email" autoComplete="username" maxLength={254} required value={email} onChange={e => setEmail(e.target.value)} />
        <label htmlFor="password">Password</label><input id="password" name="password" type="password" autoComplete={register ? 'new-password' : 'current-password'} minLength={15} maxLength={128} required value={password} onChange={e => setPassword(e.target.value)} />
        {register && <p className="hint">Use15–128 characters. Spaces and passphrases are welcome.</p>}
        <button type="submit">{busy ? 'Please wait…' : register ? 'Create account' : 'Sign in'}</button>
      </fieldset></form>
      <button className="secondary auth-switch" disabled={busy} onClick={() => { setRegister(!register); setError(''); setPassword(''); setNotice(''); history.replaceState({}, '', register ? '/login' : '/register'); }}>{register ? 'Already have an account? Sign in' : 'New here? Create an account'}</button>
    </section></main>;
}
