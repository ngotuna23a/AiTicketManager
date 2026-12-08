/** UI affordances only; backend independently enforces authorization. */
export function workflowPolicy(role?: string, userId?: string, ticket?: {
  assignee_id?: string | null; owner_id?: string; status: string;
} | null) {
  const manage = !!ticket && (role === 'ADMIN' || (role === 'STAFF' && !!userId && ticket.assignee_id === userId));
  return { manage, assign: !!ticket && role === 'ADMIN',
    claim: !!ticket && role === 'STAFF' && ticket.assignee_id === null,
    reply: !!ticket && ticket.status !== 'RESOLVED' && (manage || (role === 'CUSTOMER' && !!userId && ticket.owner_id === userId)),
  };
}
