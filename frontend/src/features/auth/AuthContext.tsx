import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { session } from '../../services/session';
import type { SessionUser } from '../../services/authSession';

const AuthContext = createContext<{ user: SessionUser | null; ready: boolean; notice: string }>({ user: null, ready: false, notice: '' });
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [, update] = useState(0);
  useEffect(() => {
    const unsubscribe = session.subscribe(() => update(v => v + 1));
    void session.refresh();
    const channel = typeof BroadcastChannel !== 'undefined' ? new BroadcastChannel('support-session') : null;
    if (channel) channel.onmessage = event => { if (event.data === 'logout') session.clear('You signed out in another tab.'); };
    return () => { unsubscribe(); channel?.close(); };
  }, []);
  return <AuthContext.Provider value={{ user: session.user, ready: session.ready, notice: session.notice }}>{children}</AuthContext.Provider>;
}
