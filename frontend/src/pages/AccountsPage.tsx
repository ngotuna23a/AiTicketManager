import { useState, type FormEvent } from 'react';
import { AccountRow } from '../components/accounts/AccountRow';
import { useToast } from '../components/layout/Toast';
import { useAuth } from '../features/auth/AuthContext';
import { useResource } from '../hooks/useResource';
import { accounts, roles, type Account } from '../services/accounts';
import type { Role } from '../services/authSession';
import { message } from '../services/api';

export function AccountsPage() {
  const auth = useAuth();
  // Route guard lives in Workspace; this also protects direct component reuse.
  return auth.user?.role === 'ADMIN' ? <AccountManagement /> : <h1>Access denied</h1>;
}
function AccountManagement() {
  const toast = useToast();
  const query = new URLSearchParams(location.search);
  const filters = new URLSearchParams();
  for (const key of ['search', 'role', 'active', 'page']) if (query.get(key)) filters.set(key, query.get(key)!);
  const { data, loading, error, reload } = useResource(signal => accounts.list(filters.toString(), signal), [filters.toString()], false);
  const [busy, setBusy] = useState(false); const [failure, setFailure] = useState('');
  const [email, setEmail] = useState(''); const [name, setName] = useState(''); const [password, setPassword] = useState('');
  async function create(event: FormEvent) {
    event.preventDefault(); if (busy) return; setBusy(true); setFailure('');
    try { await accounts.create(email, name, password); setEmail(''); setName(''); setPassword(''); toast('Staff account created.'); await reload(); }
    catch (error) { setFailure(message(error)); }
    finally { setBusy(false); }
  }
  async function save(user: Account, role: Role, active: boolean) {
    if (busy) return; setBusy(true); setFailure('');
    try { await accounts.update(user, role, active); toast('Account updated. Previous sessions were revoked.'); await reload(); }
    catch (error) { setFailure(message(error)); }
    finally { setBusy(false); }
  }
  function pageLink(page: number) { const target = new URLSearchParams(filters); target.set('page', String(page)); return `/admin/accounts?${target}`; }
  return <>
    <p className="eyebrow">ADMINISTRATION</p><div className="page-heading"><div><h1>Account management</h1><p className="muted">Role and active-state changes revoke all sessions. Existing ticket history is preserved.</p></div><button className="secondary" disabled={busy || loading} onClick={() => void reload()}>Refresh</button></div>
    <section className="card"><h2>Create staff account</h2><form className="filters" onSubmit={event => void create(event)}>
      <label>Display name<input required maxLength={80} value={name} onChange={e => setName(e.target.value)} disabled={busy} autoComplete="off" /></label>
      <label>Email<input type="email" required maxLength={254} value={email} onChange={e => setEmail(e.target.value)} disabled={busy} autoComplete="off" /></label>
      <label>Initial password<input type="password" required minLength={15} maxLength={128} value={password} onChange={e => setPassword(e.target.value)} disabled={busy} autoComplete="new-password" /></label>
      <button disabled={busy}>Create STAFF</button>
    </form><p className="muted">Use an explicit, unique password of 15–128 characters. No default password or automatic login.</p></section>
    {failure && <p className="error" role="alert">{failure} Reload the accounts before retrying a conflict.</p>}
    <section className="card list-card"><form action="/admin/accounts" method="get" className="filters">
      <label>Search accounts<input type="search" name="search" maxLength={200} defaultValue={query.get('search') || ''} /></label>
      <label>Role<select name="role" defaultValue={query.get('role') || ''}><option value="">All roles</option>{roles.map(role => <option key={role}>{role}</option>)}</select></label>
      <label>Account status<select name="active" defaultValue={query.get('active') || ''}><option value="">All states</option><option value="true">Active</option><option value="false">Inactive</option></select></label>
      <button className="secondary" type="submit">Apply filters</button><a href="/admin/accounts">Reset</a>
    </form>
    {error ? <p role="alert" className="error">{error} <button onClick={() => void reload()}>Retry</button></p> : loading ? <p role="status">Loading accounts…</p> : data && <>
      <p>{data.total} matching accounts</p>{data.items.length === 0 ? <p>No accounts match. Change filters or <a href={pageLink(1)}>return to the first page</a>.</p> : <div className="table-scroll" tabIndex={0} role="region" aria-label="Accounts table"><table><caption className="sr-only">Account permissions and active state</caption><thead><tr><th>Account</th><th>Role</th><th>Status</th><th>Action</th></tr></thead><tbody>{data.items.map(user => <AccountRow key={`${user.id}:${user.version}`} user={user} busy={busy} onSave={(role, active) => void save(user, role, active)} />)}</tbody></table></div>}
      <nav className="pagination" aria-label="Account pagination">{data.page > 1 && <a href={pageLink(data.page - 1)}>Previous</a>}<span>Page {data.page}</span>{data.page * data.page_size < data.total && <a href={pageLink(data.page + 1)}>Next</a>}</nav>
    </>}
    </section>
  </>;
}
