import type { Mode, Stats, Ticket, TicketCreate, TicketPage, TicketPatch, StaffOption, MessagePage, TicketMessage } from '../types/ticket';
import { parseTicketJSON, ticketId } from './ticketId';
import { canonicalId } from './authSession';
import { apiBase, isV2, session } from './session';

const base = apiBase;

export class ApiError extends Error {
  constructor(message: string, public status?: number) { super(message); }
}

async function requestResponse<T>(path: string, options?: RequestInit): Promise<{ data: T; response: Response }> {
  let response: Response;
  try {
    response = await fetch(`${base.replace(/\/$/, '')}${path}`, {
      ...options,
      headers: options?.body ? { 'Content-Type': 'application/json', ...options.headers } : options?.headers,
    });
  } catch {
    throw new ApiError('Cannot reach the local API. Check the backend and retry.');
  }
  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    throw new ApiError(payload?.error?.message || `Request failed (${response.status}).`, response.status);
  }
  if (response.status === 204) return { data: undefined as T, response };
  const text = await response.text();
  try {
    return { data: (path.startsWith('/tickets') ? parseTicketJSON(text) : JSON.parse(text)) as T, response };
  } catch {
    throw new ApiError('Cannot read ticket data safely. Retry with a current browser.');
  }
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  return (await requestResponse<T>(path, options)).data;
}

function record(data: Ticket): Ticket {
  canonicalId(data.id); canonicalId(data.owner_id);
  if (data.assignee_id !== null && data.assignee_id !== undefined) canonicalId(data.assignee_id);
  if (!Number.isSafeInteger(data.version) || data.version! < 1) throw new ApiError('Invalid ticket version received.', 502);
  return data;
}
function version(value?: number) {
  if (!Number.isSafeInteger(value) || value! < 1) throw new ApiError('Reload the ticket before making changes.', 409);
  return value;
}
function scopedQuery(query: string) {
  const values = new URLSearchParams(query);
  if (values.has('q')) { values.set('search', values.get('q')!); values.delete('q'); }
  return values.toString();
}
interface V2Page { items: Ticket[]; total: number; page: number; page_size: number }
const v2 = <T,>(path: string, options?: RequestInit) => session.request<T>('/api/v2' + path, options);

export const api = {
  assignees: (signal?: AbortSignal) => v2<StaffOption[]>('/staff/assignees', { signal }),
  assign: async (id: string, assigneeId: string | null, expectedVersion?: number) => record(await v2<Ticket>(`/tickets/${canonicalId(id)}/assignment`, { method: 'PUT', body: JSON.stringify({ assignee_id: assigneeId === null ? null : canonicalId(assigneeId), expected_version: version(expectedVersion) }) })),
  messages: (id: string, after?: string, signal?: AbortSignal) => v2<MessagePage>(`/tickets/${canonicalId(id)}/messages${after ? `?after_id=${canonicalId(after)}` : ''}`, { signal }),
  sendMessage: (id: string, body: string, expectedVersion?: number) => v2<{ message: TicketMessage; ticket: Ticket }>(`/tickets/${canonicalId(id)}/messages`, { method: 'POST', body: JSON.stringify({ body, expected_version: version(expectedVersion) }) }),
  stats: (signal?: AbortSignal) => isV2 ? v2<Stats>('/dashboard/stats', { signal }) : request<Stats>('/dashboard/stats', { signal }),
  list: async (query = '') => isV2 ? (await v2<V2Page>(`/tickets?${scopedQuery(query)}`)).items.map(record) : request<Ticket[]>(`/tickets${query}`),
  browse: async (query: string, signal?: AbortSignal): Promise<TicketPage> => {
    if (isV2) {
      const data = await v2<V2Page>(`/tickets?${scopedQuery(query)}`, { signal });
      return { tickets: data.items.map(record), total: data.total, page: data.page, pageSize: data.page_size };
    }
    const { data, response } = await requestResponse<Ticket[]>(`/tickets?${query}`, { signal });
    const headers = ['X-Total-Count', 'X-Page', 'X-Page-Size'].map(name => response.headers.get(name));
    if (headers.some(value => value === null)) throw new ApiError('Pagination metadata unavailable. Restart the backend with the latest code.');
    const [total, page, pageSize] = headers.map(Number);
    if (![total, page, pageSize].every(Number.isSafeInteger) || total < 0 || page < 1 || pageSize < 1) throw new ApiError('Invalid pagination metadata. Please retry.');
    return { tickets: data, total, page, pageSize };
  },
  get: async (id: string, signal?: AbortSignal) => isV2 ? record(await v2<Ticket>(`/tickets/${canonicalId(id)}`, { signal })) : request<Ticket>(`/tickets/${ticketId(id)}`, { signal }),
  create: async (data: TicketCreate) => isV2 ? record(await v2<Ticket>('/tickets', { method: 'POST', body: JSON.stringify(data) })) : request<Ticket>('/tickets', { method: 'POST', body: JSON.stringify(data) }),
  update: async (id: string, data: TicketPatch, expectedVersion?: number) => isV2 ? record(await v2<Ticket>(`/tickets/${canonicalId(id)}`, { method: 'PATCH', body: JSON.stringify({ ...data, expected_version: version(expectedVersion) }) })) : request<Ticket>(`/tickets/${ticketId(id)}`, { method: 'PATCH', body: JSON.stringify(data) }),
  remove: (id: string, expectedVersion?: number) => isV2 ? v2<void>(`/tickets/${canonicalId(id)}?expected_version=${version(expectedVersion)}`, { method: 'DELETE' }) : request<void>(`/tickets/${ticketId(id)}`, { method: 'DELETE' }),
  classify: async (id: string, expectedVersion?: number) => isV2 ? record(await v2<Ticket>(`/tickets/${canonicalId(id)}/classify`, { method: 'POST', headers: { 'Idempotency-Key': crypto.randomUUID() }, body: JSON.stringify({ expected_version: version(expectedVersion) }) })) : request<Ticket>(`/tickets/${ticketId(id)}/classify`, { method: 'POST' }),
  mode: async (signal?: AbortSignal): Promise<Mode> => {
    const spec = await request<{ 'x-ai-mode': string }>('/openapi.json', { signal });
    return ['MOCK', 'GEMINI', 'CLAUDE'].includes(spec['x-ai-mode']) ? spec['x-ai-mode'] as Mode : 'UNAVAILABLE';
  },
};
export const message = (error: unknown) => error instanceof Error ? error.message : 'Request failed. Please retry.';
