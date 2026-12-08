/** Access token stays in this instance only. Never browser storage, URL or logs. */
export type Role = 'CUSTOMER' | 'STAFF' | 'ADMIN';
export interface SessionUser { id: string; email: string; display_name: string; role: Role }
interface Access { access_token: string; expires_in: number; user: SessionUser }
type Fetcher = (input: string, init?: RequestInit) => Promise<Response>;

export class SessionError extends Error {
  status?: number;
  constructor(message: string, status?: number) { super(message); this.status = status; }
}

export function canonicalId(value: unknown): string {
  if (typeof value !== 'string' || !/^[1-9][0-9]{0,18}$/.test(value) || BigInt(value) > 9223372036854775807n) throw new SessionError('Invalid identifier received.', 502);
  return value;
}

export class AuthSession {
  private base: string;
  private fetcher: Fetcher;
  private cookieReader: () => string;
  private clock: () => number;
  private token: string | null = null;
  private expiresAt = 0;
  private refreshPromise: Promise<boolean> | null = null;
  private restoreAllowed = true;
  private restoreIdentity: string | null = null;
  private epoch = 0;
  private listeners = new Set<(event?: 'login' | 'clear') => void>();
  user: SessionUser | null = null;
  ready = false;
  notice = '';

  constructor(base: string, fetcher: Fetcher, cookieReader: () => string, clock: () => number = Date.now) {
    const url = new URL(base);
    if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password || (url.pathname !== '/' && url.pathname !== '') || url.search || url.hash) throw new Error('Configure an API origin without credentials or path.');
    this.base = url.origin; this.fetcher = fetcher; this.cookieReader = cookieReader; this.clock = clock;
  }

  subscribe(callback: (event?: 'login' | 'clear') => void) { this.listeners.add(callback); return () => { this.listeners.delete(callback); }; }
  private publish(event?: 'login' | 'clear') { for (const listener of this.listeners) listener(event); }
  clear(notice = '') {
    this.epoch++; this.refreshPromise = null; this.restoreAllowed = false;
    this.token = null; this.expiresAt = 0; this.user = null; this.notice = notice; this.ready = true; this.publish('clear');
  }

  private csrf() {
    const item = this.cookieReader().split(';').map(v => v.trim()).find(v => v.startsWith('csrf_token='));
    try { const value = decodeURIComponent(item?.slice('csrf_token='.length) || ''); return value.length <= 256 ? value : ''; }
    catch { return ''; }
  }

  private accept(data: Access, event?: 'login') {
    if (typeof data.access_token !== 'string' || !data.access_token || data.access_token.length > 8192 || !Number.isInteger(data.expires_in) || data.expires_in < 1 || data.expires_in > 900
      || !data.user || !['CUSTOMER', 'STAFF', 'ADMIN'].includes(data.user.role)) throw new SessionError('Invalid session response.', 502);
    canonicalId(data.user.id);
    this.token = data.access_token; this.expiresAt = this.clock() + data.expires_in * 1000;
    this.user = data.user; this.restoreIdentity = data.user.id; this.restoreAllowed = false; this.ready = true; this.notice = ''; this.publish(event);
  }

  private async fetchResponse(path: string, init: RequestInit = {}) {
    if (!path.startsWith('/api/v2/')) throw new SessionError('Invalid API route.');
    try { return await this.fetcher(this.base + path, { ...init, credentials: 'include', headers: { ...(init.body ? { 'Content-Type': 'application/json' } : {}), ...init.headers } }); }
    catch (error) {
      if (error instanceof Error && error.name === 'AbortError') throw error;
      throw new SessionError('Cannot reach the local API. Check the backend and retry.');
    }
  }

  private async result<T>(response: Response): Promise<T> {
    if (response.status === 204) return undefined as T;
    const payload = await response.json().catch(() => null);
    if (!response.ok) throw new SessionError(payload?.message || 'Request could not be completed.', response.status);
    if (payload === null) throw new SessionError('Invalid API response.', 502);
    return payload as T;
  }

  async register(email: string, display_name: string, password: string) {
    return this.result<SessionUser>(await this.fetchResponse('/api/v2/auth/register', { method: 'POST', body: JSON.stringify({ email, display_name, password }) }));
  }

  async login(email: string, password: string) {
    this.clear();
    const epoch = this.epoch;
    const data = await this.result<Access>(await this.fetchResponse('/api/v2/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) }));
    if (epoch !== this.epoch) throw new SessionError('Session changed. Sign in again.', 401);
    this.accept(data, 'login');
  }

  async restore(expectedUserId: string | null = null): Promise<boolean> {
    if (!this.ready && !this.user && this.restoreAllowed) {
      try {
        if (expectedUserId !== null) {
          const id = canonicalId(expectedUserId);
          if (this.restoreIdentity && this.restoreIdentity !== id) throw new SessionError('Conflicting session identity.');
          this.restoreIdentity = id;
        }
      }
      catch { this.clear('Sign in again to continue.'); return false; }
    }
    return this.refresh();
  }

  async refresh(): Promise<boolean> {
    if (!this.user && !this.restoreAllowed) return false;
    if (this.refreshPromise) return this.refreshPromise;
    const csrf = this.csrf();
    if (!csrf) { this.clear(); return false; }
    const epoch = this.epoch;
    const expectedUserId = this.user?.id || this.restoreIdentity;
    const pending = (async () => {
      try {
        const data = await this.result<Access>(await this.fetchResponse('/api/v2/auth/refresh', { method: 'POST', headers: { 'X-CSRF-Token': csrf } }));
        if (epoch !== this.epoch) return false;
        const pinnedUserId = expectedUserId || this.restoreIdentity;
        if (pinnedUserId && data.user?.id !== pinnedUserId) {
          this.clear('Account changed in another tab. Sign in again.'); return false;
        }
        this.accept(data); return epoch === this.epoch && this.user !== null;
      } catch (error) {
        if (epoch === this.epoch) this.clear(error instanceof SessionError && error.status === 401 ? 'Session expired. Sign in again.' : 'Could not restore your session. Sign in again.');
        return false;
      }
    })();
    this.refreshPromise = pending;
    try { return await pending; } finally { if (this.refreshPromise === pending) this.refreshPromise = null; }
  }

  async logout() {
    const csrf = this.csrf(); this.clear(); const epoch = this.epoch;
    try { await this.result<void>(await this.fetchResponse('/api/v2/auth/logout', { method: 'POST', headers: { 'X-CSRF-Token': csrf } })); }
    catch (error) {
      if (epoch === this.epoch) this.clear('Could not confirm server sign-out. Sign in again.');
      throw error;
    }
    if (epoch !== this.epoch) throw new SessionError('Session changed. Sign in again.', 401);
  }

  async request<T>(path: string, init: RequestInit = {}): Promise<T> {
    const epoch = this.epoch;
    const sameSession = () => { if (epoch !== this.epoch) throw new SessionError('Session changed. Reload before continuing.', 401); };
    if (init.signal?.aborted) throw new DOMException('Aborted', 'AbortError');
    if (!this.token || this.clock() >= this.expiresAt - 10000) {
      if (!await this.refresh()) throw new SessionError('Sign in to continue.', 401);
    }
    sameSession();
    const authorized = () => ({ ...init, headers: { ...init.headers, Authorization: 'Bearer ' + this.token } });
    let response = await this.fetchResponse(path, authorized());
    sameSession();
    // Only idempotent reads may be repeated. Mutations/classification are never resent.
    if (response.status === 401 && (!init.method || init.method === 'GET') && !init.signal?.aborted) {
      const restored = await this.refresh();
      sameSession();
      if (restored) response = await this.fetchResponse(path, authorized());
      sameSession();
    }
    if (response.status === 401) this.clear('Session expired. Sign in again.');
    const result = await this.result<T>(response);
    sameSession();
    return result;
  }
}
