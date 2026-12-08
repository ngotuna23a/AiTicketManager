import { useState } from 'react';
import { flashNotice } from '../components/layout/Toast';
import { TicketForm } from '../components/tickets/TicketForm';
import { useResource } from '../hooks/useResource';
import { api } from '../services/api';
import { categories, label, priorities, statuses } from '../types/ticket';
import { isV2, ticketListPath, ticketPath } from '../services/session';
import { useAuth } from '../features/auth/AuthContext';

export function TicketListPage({ initialCreate = false }: { initialCreate?: boolean }) {
  const auth = useAuth();
  const canCreate = !isV2 || auth.user?.role === 'CUSTOMER';
  const listPath = ticketListPath();
  const [creating, setCreating] = useState(initialCreate && canCreate);
  const query = new URLSearchParams(window.location.search);
  const filters = new URLSearchParams();
  for (const key of ['status', 'priority', 'category', 'q', 'sort', 'page', 'page_size', ...(isV2 && !canCreate ? ['assignment'] : [])]) {
    if (query.get(key)) filters.set(key, query.get(key)!);
  }
  if (!filters.has('page')) filters.set('page', '1');
  if (!filters.has('page_size')) filters.set('page_size', '10');
  const queryString = filters.toString();
  const requestedSize = Number(filters.get('page_size'));
  const validSize = Number.isInteger(requestedSize) && requestedSize >= 1 && requestedSize <= 100;
  const pageSizes = Array.from(new Set([10, 25, 50, 100, ...(validSize ? [requestedSize] : [])])).sort((a, b) => a - b);
  const { data, loading, error, reload } = useResource(signal => api.browse(queryString, signal), [queryString]);
  function pageLink(page: number) {
    const target = new URLSearchParams(filters); target.set('page', String(page));
    return `${listPath}?${target}`;
  }
  const pageCount = data ? Math.ceil(data.total / data.pageSize) : 0;
  return <>
    <p className="eyebrow">REQUEST MANAGEMENT</p>
    <div className="page-heading"><div><h1>{isV2 && canCreate ? 'My tickets' : 'Tickets'}</h1><p className="muted">{isV2 && canCreate ? 'Send a request and follow its progress.' : 'Find, triage and move requests forward.'}</p></div><div className="actions"><button className="secondary" onClick={() => void reload()} disabled={loading}>Refresh</button>{canCreate && <button onClick={() => setCreating(true)} disabled={creating}>+ Create ticket</button>}</div></div>
    {creating && canCreate && <TicketForm onSaved={t => { flashNotice('Ticket created.'); window.location.href = ticketPath(t.id); }} onCancel={() => setCreating(false)} />}
    <section className="card list-card"><form className="filters browse-filters" action={listPath} method="get">
      <label className="search-field">Search tickets<input type="search" name="q" maxLength={200} defaultValue={query.get('q') || ''} placeholder="Search title or description" /></label>
      <label>Status<select name="status" defaultValue={query.get('status') || ''}><option value="">All statuses</option>{statuses.map(s => <option key={s} value={s}>{label(s)}</option>)}</select></label>
      <label>Priority<select name="priority" defaultValue={query.get('priority') || ''}><option value="">All priorities</option>{priorities.map(p => <option key={p} value={p}>{label(p)}</option>)}</select></label>
      <label>Category<select name="category" defaultValue={query.get('category') || ''}><option value="">All categories</option>{categories.map(c => <option key={c} value={c}>{label(c)}</option>)}</select></label>
      {isV2 && !canCreate && <label>Assignment<select name="assignment" defaultValue={query.get('assignment') || 'all'}><option value="all">All</option><option value="mine">My tickets</option><option value="unassigned">Unassigned</option></select></label>}
      <label>Sort by<select name="sort" defaultValue={query.get('sort') || 'newest'}><option value="newest">Newest first</option><option value="oldest">Oldest first</option><option value="priority">Highest priority</option><option value="updated">Recently updated</option></select></label>
      <label>Rows per page<select name="page_size" defaultValue={String(validSize ? requestedSize : 10)}>{pageSizes.map(size => <option key={size} value={size}>{size}</option>)}</select></label>
      <div className="filter-actions"><button type="submit" className="secondary">Apply filters</button><a href={listPath}>Reset</a></div>
    </form>
    {error ? <div role="alert" className="error">{error} <button onClick={() => void reload()} className="secondary">Retry</button></div> : loading ? <p className="loading-state" role="status">Loading tickets…</p> : data && <>
      <div className="list-summary"><span>{data.total} matching {data.total === 1 ? 'ticket' : 'tickets'}</span><span className="muted">{data.tickets.length ? `${(data.page - 1) * data.pageSize + 1}–${(data.page - 1) * data.pageSize + data.tickets.length} shown` : '0 shown'}</span></div>
      {data.tickets.length === 0 ? <div className="empty"><h2>No tickets match</h2><p>Change your filters, return to the first page or create a new request.</p><a href={pageLink(1)}>First page</a></div> : <><p className="table-hint muted">Scroll the table horizontally to see all columns.</p><div className="table-scroll" tabIndex={0} role="region" aria-label="Tickets table, scroll horizontally for all columns"><table><caption className="sr-only">Support tickets, ordered by the selected sort</caption><thead><tr><th>Ticket</th><th>Status</th><th>Priority</th><th>Category</th>{isV2 && <th>Assigned staff</th>}<th>Created</th></tr></thead><tbody>{data.tickets.map(t => <tr key={t.id}><td><a className="ticket-title" href={ticketPath(t.id)}>{t.title}</a><small className="muted">#{t.id}</small></td><td><span className={`badge ${t.status}`}>{label(t.status)}</span></td><td><span className={`badge ${t.priority}`}>{label(t.priority)}</span></td><td>{t.category ? label(t.category) : 'Unclassified'}</td>{isV2 && <td>{t.assignee_name || 'Unassigned'}</td>}<td><time dateTime={t.created_at}>{new Date(t.created_at).toLocaleDateString()}</time></td></tr>)}</tbody></table></div></>}
      <nav className="pagination" aria-label="Pagination">
        {data.page > 1 ? <a className="button secondary" href={pageLink(data.page - 1)} aria-label="Previous page">← Previous</a> : <button className="secondary" disabled aria-label="Previous page">← Previous</button>}
        <span>{data.page <= Math.max(1, pageCount) ? `Page ${data.page} of ${Math.max(1, pageCount)}` : `Page ${data.page} · ${pageCount} available`}</span>
        {data.page < pageCount ? <a className="button secondary" href={pageLink(data.page + 1)} aria-label="Next page">Next →</a> : <button className="secondary" disabled aria-label="Next page">Next →</button>}
      </nav>
    </>}
    </section>
  </>;
}
