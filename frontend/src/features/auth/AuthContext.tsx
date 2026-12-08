import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { session } from '../../services/session';
import type { SessionUser } from '../../services/authSession';

const AuthContext = createContext<{ user: SessionUser | null; ready: boolean; notice: string }>({ user: null, ready: false, notice: '' });
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [, update] = useState(0);
  useEffect(() => {
    // Persist only a nonsecret per-tab barrier/canonical ID; never email/tokens.
    const barrier = 'support-explicit-login-required';
    const identity = 'support-last-user-id';
    const channel = typeof BroadcastChannel !== 'undefined' ? new BroadcastChannel('support-session') : null;
    const unsubscribe = session.subscribe(event => {
      try {
        if (session.user) sessionStorage.setItem(identity, session.user.id);
        if (event === 'clear') sessionStorage.setItem(barrier, '1');
        if (event === 'login') sessionStorage.setItem(barrier, '0');
      } catch {
        if (event !== 'login' && session.user) session.clear('Sign in again to continue.');
      }
      if (event === 'login') channel?.postMessage('login');
      update(v => v + 1);
    });
    if (channel) channel.onmessage = event => {
      if (event.data === 'logout' || event.data === 'login') session.clear('Authentication changed in another tab. Sign in again.');
    };
    try {
      const blocked = sessionStorage.getItem(barrier) === '1';
      sessionStorage.setItem(barrier, blocked ? '1' : '0');
      if (blocked) session.clear('Sign in again to continue.');
      else void session.restore(sessionStorage.getItem(identity));
    } catch { session.clear('Sign in again to continue.'); }
    return () => { unsubscribe(); channel?.close(); };
  }, []);
  return <AuthContext.Provider value={{ user: session.user, ready: session.ready, notice: session.notice }}>{children}</AuthContext.Provider>;
}
