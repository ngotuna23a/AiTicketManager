import { AuthSession } from './authSession';

export const isV2 = import.meta.env.VITE_APP_VERSION !== 'v1';
export const apiBase = import.meta.env.VITE_API_BASE_URL || (import.meta.env.PROD && typeof window !== 'undefined' ? window.location.origin : 'http://127.0.0.1:8000');
export const session = new AuthSession(apiBase, (url, options) => fetch(url, options), () => document.cookie);
export const ticketListPath = () => !isV2 ? '/tickets' : session.user?.role === 'CUSTOMER' ? '/customer/tickets' : '/staff/tickets';
export const ticketPath = (id: string) => `${ticketListPath()}/${id}`;
