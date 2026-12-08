import { useState } from 'react';
import type { FormEvent } from 'react';
import type { Ticket } from '../../types/ticket';
import { useResource } from '../../hooks/useResource';
import { api, message } from '../../services/api';
import { workflowPolicy } from '../../services/workflowPolicy';
import { useAuth } from '../../features/auth/AuthContext';
import { useToast } from '../layout/Toast';
import { ConversationMessages } from './ConversationMessages';

export function TicketWorkflow({ ticket, disabled, onBusy, onChange, onReload }: {
  ticket: Ticket; disabled: boolean; onBusy: (busy: boolean) => void;
  onChange: (ticket: Ticket) => void; onReload: () => void;
}) {
  const { user } = useAuth();
  const policy = workflowPolicy(user?.role, user?.id, ticket);
  const thread = useResource(signal => api.messages(ticket.id, undefined, signal), [ticket.id, ticket.version], false);
  const staff = useResource(async signal => policy.assign ? api.assignees(signal) : [], [policy.assign], false);
  const [draft, setDraft] = useState('');
  const [error, setError] = useState('');
  const notify = useToast();
  async function assign(target: string | null) {
    if (disabled) return;
    onBusy(true); setError('');
    try { onChange(await api.assign(ticket.id, target, ticket.version)); notify('Assignment updated.'); }
    catch (e) { setError(message(e)); } finally { onBusy(false); }
  }
  async function send(event: FormEvent) {
    event.preventDefault();
    if (disabled || !policy.reply || !draft.trim()) return;
    onBusy(true); setError('');
    try { const result = await api.sendMessage(ticket.id, draft.trim(), ticket.version); onChange(result.ticket); setDraft(''); notify('Message sent.'); }
    catch (e) { setError(message(e)); } finally { onBusy(false); }
  }
  async function more() {
    if (disabled || !thread.data?.next_cursor) return;
    onBusy(true); setError('');
    try { const page = await api.messages(ticket.id, thread.data.next_cursor); thread.setData({ items: [...thread.data.items, ...page.items], next_cursor: page.next_cursor }); }
    catch (e) { setError(message(e)); } finally { onBusy(false); }
  }
  return <>
    <section className="card"><h2>Assigned staff</h2><p>{ticket.assignee_name || 'Unassigned'}</p>
      {policy.claim && <button disabled={disabled} onClick={() => void assign(user!.id)}>Claim ticket</button>}
      {policy.assign && <label>Assign active staff<select aria-label="Assign active staff" value={ticket.assignee_id || ''} disabled={disabled || staff.loading || !!staff.error} onChange={event => void assign(event.target.value || null)}>
        <option value="">Unassigned</option>
        {ticket.assignee_id && !staff.data?.some(s => s.id === ticket.assignee_id) && <option value={ticket.assignee_id} disabled>{ticket.assignee_name} (unavailable)</option>}
        {staff.data?.map(s => <option key={s.id} value={s.id}>{s.display_name}</option>)}
      </select></label>}
      {staff.error && <p role="alert">{staff.error} <button disabled={disabled} onClick={() => void staff.reload()}>Retry staff lookup</button></p>}
      {user?.role === 'STAFF' && !policy.manage && <p className="muted">Claim an unassigned ticket before processing, classifying or replying.</p>}
    </section>
    <section className="card"><div className="section-heading"><h2>Conversation</h2><button className="secondary" disabled={disabled || thread.loading} onClick={() => { setError(''); onReload(); void thread.reload(); }}>Refresh conversation</button></div>
      {error && <p role="alert" className="error">{error} <button disabled={disabled} onClick={onReload}>Reload ticket</button></p>}
      {thread.error ? <p role="alert" className="error">{thread.error} <button disabled={disabled} onClick={() => void thread.reload()}>Retry conversation</button></p>
        : thread.loading ? <p role="status">Loading conversation...</p>
          : thread.data && <><ConversationMessages items={thread.data.items} />
            {thread.data.items.length === 0 && <p className="muted">No messages yet.</p>}
            {thread.data.next_cursor && <button className="secondary" disabled={disabled} onClick={() => void more()}>Load next messages</button>}</>}
      {ticket.status === 'RESOLVED' ? <p className="notice">Resolved tickets do not accept messages. Support must reopen the ticket first.</p>
        : policy.reply ? <form onSubmit={event => void send(event)}><label>Message<textarea required maxLength={4000} rows={4} value={draft} onChange={event => setDraft(event.target.value)} disabled={disabled} /></label><p className="muted">Plain text only. Sent messages cannot be edited or deleted.</p><button disabled={disabled || !draft.trim()}>Send message</button></form>
          : <p className="muted">Only the customer, assigned staff or an administrator can reply.</p>}
    </section>
  </>;
}
