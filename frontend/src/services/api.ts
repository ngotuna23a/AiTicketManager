import type { Mode, Stats, Ticket, TicketCreate, TicketPage, TicketPatch } from '../types/ticket';

const base = (import.meta as ImportMeta & { env: Record<string, string> }).env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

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
  return { data: response.status === 204 ? undefined as T : await response.json() as T, response };
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  return (await requestResponse<T>(path, options)).data;
}

export const api = {
  stats: (signal?: AbortSignal) => request<Stats>('/dashboard/stats', { signal }),
  list: (query = '') => request<Ticket[]>(`/tickets${query}`),
  browse: async (query: string, signal?: AbortSignal): Promise<TicketPage> => {
    const { data, response } = await requestResponse<Ticket[]>(`/tickets?${query}`, { signal });
    const headers = ['X-Total-Count', 'X-Page', 'X-Page-Size'].map(name => response.headers.get(name));
    if (headers.some(value => value === null)) throw new ApiError('Pagination metadata unavailable. Restart the backend with the latest code.');
    const [total, page, pageSize] = headers.map(Number);
    if (![total, page, pageSize].every(Number.isSafeInteger) || total < 0 || page < 1 || pageSize < 1) throw new ApiError('Invalid pagination metadata. Please retry.');
    return { tickets: data, total, page, pageSize };
  },
  get: (id: number, signal?: AbortSignal) => request<Ticket>(`/tickets/${id}`, { signal }),
  create: (data: TicketCreate) => request<Ticket>('/tickets', { method: 'POST', body: JSON.stringify(data) }),
  update: (id: number, data: TicketPatch) => request<Ticket>(`/tickets/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
  remove: (id: number) => request<void>(`/tickets/${id}`, { method: 'DELETE' }),
  classify: (id: number) => request<Ticket>(`/tickets/${id}/classify`, { method: 'POST' }),
  mode: async (signal?: AbortSignal): Promise<Mode> => {
    const spec = await request<{ 'x-ai-mode': string }>('/openapi.json', { signal });
    return spec['x-ai-mode'] === 'MOCK' || spec['x-ai-mode'] === 'GEMINI' ? spec['x-ai-mode'] : 'UNAVAILABLE';
  },
};
export const message = (error: unknown) => error instanceof Error ? error.message : 'Request failed. Please retry.';
