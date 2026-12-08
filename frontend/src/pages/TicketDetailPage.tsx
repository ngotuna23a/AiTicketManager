import { useState } from 'react';
import { flashNotice, useToast } from '../components/layout/Toast';
import { TicketForm } from '../components/tickets/TicketForm';
import { useResource } from '../hooks/useResource';
import { api, message } from '../services/api';
import { label, modeLabel } from '../types/ticket';
import { useAuth } from '../features/auth/AuthContext';
import { isV2, ticketListPath } from '../services/session';
import { workflowPolicy } from '../services/workflowPolicy';
import { TicketWorkflow } from '../components/tickets/TicketWorkflow';

export function TicketDetailPage({ id }: { id: string }) {
  const auth = useAuth();
  const canDelete = !isV2 || auth.user?.role === 'ADMIN';
  const canEditText = !isV2 || auth.user?.role === 'ADMIN';
  const record = useResource(signal => api.get(id, signal), [id], false);
  const provider = useResource(signal => api.mode(signal), [], false);
  const ticket = record.data;
  const canManage = !isV2 || workflowPolicy(auth.user?.role, auth.user?.id, ticket).manage;
  const mode = provider.data || 'UNAVAILABLE';
  const [busy, setBusy] = useState(false);
  const [editing, setEditing] = useState(false);
  const [actionError, setActionError] = useState('');
  const notify = useToast();
  const pending = busy || record.loading || provider.loading;
  function reload() { setActionError(''); setEditing(false); void record.reload(); void provider.reload(); }
  async function classify() {
    if (pending || mode === 'UNAVAILABLE') return;
    setBusy(true); setActionError(''); notify(null);
    try { record.setData(await api.classify(id, ticket?.version)); notify('Classification saved. Review or edit the category and priority.'); }
    catch (e) { setActionError(message(e)); }
    finally { setBusy(false); }
  }
  async function remove() {
    if (pending || !window.confirm(`Delete "${ticket?.title}" (#${id})? This cannot be undone.`)) return;
    setBusy(true); setActionError(''); notify(null);
    try { await api.remove(id, ticket?.version); flashNotice('Ticket deleted.'); window.location.href = ticketListPath(); }
    catch (e) { setActionError(message(e)); setBusy(false); }
  }
  const error = record.error || actionError;
  return <>
    <a className="back-link" href={ticketListPath()}>← Back to tickets</a>
    {error && <div role="alert" className="error">{error} <button className="secondary" onClick={reload} disabled={pending}>Reload</button></div>}
    {record.loading ? <p role="status">Loading ticket…</p> : ticket && <>
      <p className="eyebrow">TICKET #{ticket.id}</p>
      <div className="page-heading"><h1>{ticket.title}</h1><div className="actions">{canManage && <button className="secondary" onClick={() => { setActionError(''); notify(null); setEditing(true); }} disabled={pending || editing}>Edit</button>}{canDelete && <button className="danger" onClick={remove} disabled={pending || editing}>Delete</button>}</div></div>
      {editing && canManage ? <TicketForm key={ticket.updated_at} ticket={ticket} canEditText={canEditText} onSaved={t => { record.setData(t); setActionError(''); setEditing(false); notify('Ticket updated.'); }} onCancel={() => setEditing(false)} /> : <>
        <section className="card"><div className="ticket-meta"><span className={`badge ${ticket.status}`}>{label(ticket.status)}</span><span className={`badge ${ticket.priority}`}>{label(ticket.priority)}</span><span className="muted">{ticket.category ? label(ticket.category) : 'Unclassified'}</span></div><h2>Description</h2><p className="description">{ticket.description}</p></section>
        <section className="card ai-card"><div className="section-heading"><div><p className="eyebrow">AI ASSISTANCE</p><h2>Classification</h2></div><span className="mode">Backend mode: {modeLabel(mode)}</span></div>
          {provider.error && <p role="alert" className="error">Provider mode unavailable. Reload before classifying. <button className="secondary" onClick={reload} disabled={pending}>Reload</button></p>}
          {canManage && (mode === 'GEMINI' || mode === 'CLAUDE') && <p className="notice">{modeLabel(mode)}: classifying may send this request to an external provider. Separate Owner approval and budget authorization are required.</p>}
          <p className="description">{ticket.summary || (canManage ? 'No classification yet. Generate a category, priority and short summary when you are ready.' : 'Your support team will review this request.')}</p>
          {ticket.classification_source && <p className="muted">Last classification: {modeLabel(ticket.classification_source)} · {ticket.classified_at && new Date(ticket.classified_at).toLocaleString()}</p>}
          <p className="muted">{canManage ? 'Suggestions are saved only after validation. Review the category and priority before continuing. Provider errors keep the saved result; classification is never retried automatically.' : 'Category and priority are reviewed by the support team. Follow status changes here.'}</p>
          {canManage && <button onClick={classify} disabled={pending || mode === 'UNAVAILABLE'}>{busy ? 'Processing…' : 'Classify ticket'}</button>}
        </section>
      </>}
      {isV2 && <TicketWorkflow ticket={ticket} disabled={pending || editing} onBusy={setBusy} onChange={record.setData} onReload={reload} />}
      <p className="muted timestamps">Created {new Date(ticket.created_at).toLocaleString()} · Updated {new Date(ticket.updated_at).toLocaleString()}</p>
    </>}
  </>;
}
