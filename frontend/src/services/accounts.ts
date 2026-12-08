import { canonicalId, type Role, type SessionUser } from './authSession';
import { session } from './session';

export interface Account extends SessionUser { is_active: boolean; version: number; created_at: string; updated_at: string }
export interface AccountPage { items: Account[]; total: number; page: number; page_size: number }
export const roles: Role[] = ['CUSTOMER', 'STAFF', 'ADMIN'];

function account(value: Account): Account {
  canonicalId(value.id);
  if (!roles.includes(value.role) || typeof value.is_active !== 'boolean' || !Number.isSafeInteger(value.version) || value.version < 1) throw new Error('Invalid account data. Reload before saving.');
  return value;
}
export const accounts = {
  list: async (query: string, signal?: AbortSignal) => {
    const data = await session.request<AccountPage>(`/api/v2/admin/users?${query}`, { signal });
    data.items = data.items.map(account); return data;
  },
  create: async (email: string, display_name: string, password: string) => account(await session.request<Account>('/api/v2/admin/users', { method: 'POST', body: JSON.stringify({ email, display_name, password }) })),
  update: async (user: Account, role: Role, is_active: boolean) => {
    account(user);
    const updated = account(await session.request<Account>(`/api/v2/admin/users/${canonicalId(user.id)}`, { method: 'PATCH', body: JSON.stringify({ role, is_active, expected_version: user.version }) }));
    if (updated.id === session.user?.id && updated.version !== user.version) {
      session.clear('Your account permissions changed. Sign in again.');
      if (typeof BroadcastChannel !== 'undefined') { const channel = new BroadcastChannel('support-session'); channel.postMessage('logout'); channel.close(); }
    }
    return updated;
  },
};
