import type { TicketMessage } from '../../types/ticket';

export function ConversationMessages({ items }: { items: TicketMessage[] }) {
  return <ol className="message-list" aria-label="Ticket conversation">{items.map(item =>
    <li key={item.id}><strong>{item.sender.display_name}</strong>
      <time dateTime={item.created_at}>{new Date(item.created_at).toLocaleString()}</time>
      <p className="description">{item.body}</p>
    </li>)}</ol>;
}
