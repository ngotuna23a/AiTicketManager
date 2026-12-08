import { useState, type FormEvent } from 'react';
import { api, message } from '../../services/api';
import { categories, label, priorities, statuses, type Category, type Priority, type Status, type Ticket } from '../../types/ticket';

export function TicketForm({ ticket, onSaved, onCancel, canEditText = true }: { ticket?: Ticket; onSaved: (ticket: Ticket) => void; onCancel: () => void; canEditText?: boolean }) {
  const [title, setTitle] = useState(ticket?.title || '');
  const [description, setDescription] = useState(ticket?.description || '');
  const [status, setStatus] = useState<Status>(ticket?.status || 'OPEN');
  const [priority, setPriority] = useState<Priority>(ticket?.priority || 'MEDIUM');
  const [category, setCategory] = useState<Category | ''>(ticket?.category || '');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (busy) return;
    if (!title.trim() || !description.trim()) { setError('Title and description cannot be blank.'); return; }
    setBusy(true); setError('');
    try {
      const data = { title: title.trim(), description: description.trim() };
      const saved = ticket ? await api.update(ticket.id, { ...(canEditText ? data : {}), status, priority, category: category || null }, ticket.version) : await api.create(data);
      onSaved(saved);
    } catch (e) { setError(message(e)); }
    finally { setBusy(false); }
  }
  return <section className="card form-card" aria-label={ticket ? 'Edit ticket form' : 'Create ticket form'}>
    <h2>{ticket ? 'Edit ticket' : 'Create a ticket'}</h2>
    <p className="muted">{ticket ? canEditText ? 'Changing the title or description clears the previous AI summary.' : 'Review labels and move this request forward.' : 'Describe your request so the support team can help.'}</p>
    {error && <p role="alert" className="error">{error}</p>}
    <form onSubmit={submit}><fieldset disabled={busy}>
      <label htmlFor="title">Title <span className="hint">up to 120 characters</span></label>
      <input id="title" name="title" value={title} onChange={e => setTitle(e.target.value)} required maxLength={120} autoFocus readOnly={!canEditText} />
      <label htmlFor="description">Description <span className="hint">up to 2,000 characters</span></label>
      <textarea id="description" name="description" value={description} onChange={e => setDescription(e.target.value)} required maxLength={2000} rows={5} readOnly={!canEditText} />
      {ticket && <div className="form-grid">
        <label>Status<select value={status} onChange={e => setStatus(e.target.value as Status)}>{statuses.map(s => <option key={s}>{s}</option>)}</select></label>
        <label>Priority<select value={priority} onChange={e => setPriority(e.target.value as Priority)}>{priorities.map(p => <option key={p}>{p}</option>)}</select></label>
        <label>Category<select value={category} onChange={e => setCategory(e.target.value as Category | '')}><option value="">Unclassified</option>{categories.map(c => <option key={c} value={c}>{label(c)}</option>)}</select></label>
      </div>}
      <div className="actions"><button type="submit">{busy ? 'Saving…' : ticket ? 'Save changes' : 'Create ticket'}</button><button className="secondary" type="button" onClick={onCancel}>Cancel</button></div>
    </fieldset></form>
  </section>;
}
