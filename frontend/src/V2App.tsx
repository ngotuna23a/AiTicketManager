import { useEffect, useState } from 'react';
import { Layout } from './components/layout/Layout';
import { ToastProvider } from './components/layout/Toast';
import { AuthPage } from './features/auth/AuthPage';
import { AuthProvider, useAuth } from './features/auth/AuthContext';
import { DashboardPage } from './pages/DashboardPage';
import { AccountsPage } from './pages/AccountsPage';
import { TicketDetailPage } from './pages/TicketDetailPage';
import { TicketListPage } from './pages/TicketListPage';
import { canonicalId } from './services/authSession';
import { session, ticketListPath } from './services/session';

function Workspace() {
  const auth = useAuth(); const [logoutBusy, setLogoutBusy] = useState(false); const [error, setError] = useState('');
  const requested = location.pathname.replace(/\/$/, '') || '/';
  const landing = ticketListPath();
  const publicPath = ['/', '/login', '/register', '/tickets'].includes(requested);
  const path = publicPath && auth.user ? landing : requested;
  useEffect(() => {
    if (auth.ready && auth.user && publicPath) history.replaceState({}, '', landing + location.search);
    if (auth.ready && !auth.user && !['/login', '/register'].includes(requested)) history.replaceState({}, '', '/login');
  }, [auth.ready, auth.user, publicPath, requested, landing]);
  async function logout() {
    if (logoutBusy) return; setLogoutBusy(true); setError('');
    try {
      await session.logout();
      if (typeof BroadcastChannel !== 'undefined') { const channel = new BroadcastChannel('support-session'); channel.postMessage('logout'); channel.close(); }
      history.replaceState({}, '', '/login');
    } catch (error) { setError(error instanceof Error ? error.message : 'Could not sign out. Try again.'); }
    finally { setLogoutBusy(false); }
  }
  if (!auth.ready) return <main className="auth-page"><p role="status">Restoring your session…</p></main>;
  if (!auth.user) return <AuthPage />;
  const customer = auth.user.role === 'CUSTOMER';
  const crossRole = (customer && path.startsWith('/staff')) || (!customer && path.startsWith('/customer')) || (path.startsWith('/admin') && auth.user.role !== 'ADMIN');
  const match = /^\/(customer|staff)\/tickets\/([0-9]+)$/.exec(path);
  let id: string | undefined;
  try { if (match) id = canonicalId(match[2]); } catch { /* Invalid identifiers render not found without an API call. */ }
  const content = crossRole ? <><h1>Access denied</h1><p>You do not have access to this workspace.</p><a href={landing}>Return to your tickets</a></>
    : path === landing ? <TicketListPage />
    : customer && path === '/customer/tickets/new' ? <TicketListPage initialCreate />
    : !customer && path === '/staff/dashboard' ? <DashboardPage />
    : auth.user.role === 'ADMIN' && path === '/admin' ? <DashboardPage />
    : auth.user.role === 'ADMIN' && path === '/admin/accounts' ? <AccountsPage />
    : id ? <TicketDetailPage id={id} />
    : <><h1>Page not found</h1><a href={landing}>Go to tickets</a></>;
  return <Layout user={auth.user} onLogout={() => void logout()} logoutBusy={logoutBusy}>{error && <p className="error" role="alert">{error}</p>}{content}</Layout>;
}

export function V2App() { return <AuthProvider><ToastProvider><Workspace /></ToastProvider></AuthProvider>; }
