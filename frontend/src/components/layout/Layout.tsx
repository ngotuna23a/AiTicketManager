import type { ReactNode } from 'react';
import type { SessionUser } from '../../services/authSession';
import { isV2, ticketListPath } from '../../services/session';

export function Layout({ children, user, onLogout, logoutBusy = false }: { children: ReactNode; user?: SessionUser; onLogout?: () => void; logoutBusy?: boolean }) {
  const dashboard = ['/', '/staff/dashboard', '/admin'].includes(window.location.pathname);
  const accounts = window.location.pathname === '/admin/accounts';
  return <>
    <a className="skip" href="#main">Skip to content</a>
    <header className="header"><div className="header-inner">
      <a href="/" className="brand"><span className="brand-mark">D</span><span>Desk<small>{isV2 ? 'AI CUSTOMER SUPPORT' : 'AI TICKET MANAGEMENT'}</small></span></a>
      <nav aria-label="Main navigation">{(!user || user.role !== 'CUSTOMER') && <a href={isV2 ? user?.role === 'ADMIN' ? '/admin' : '/staff/dashboard' : '/'} aria-current={dashboard ? 'page' : undefined}>Dashboard</a>}<a href={ticketListPath()} aria-current={!dashboard && !accounts ? 'page' : undefined}>{user?.role === 'CUSTOMER' ? 'My tickets' : 'Tickets'}</a>{user?.role === 'ADMIN' && <a href="/admin/accounts" aria-current={accounts ? 'page' : undefined}>Accounts</a>}</nav>
      {user ? <div className="session-label"><span>{user.display_name}<small>{user.role === 'CUSTOMER' ? 'Customer workspace' : user.role === 'ADMIN' ? 'Admin · shared workspace' : 'Staff workspace'}</small></span><button className="secondary" onClick={onLogout} disabled={logoutBusy}>{logoutBusy ? 'Signing out…' : 'Sign out'}</button></div> : <span className="local-label">LOCAL WORKSPACE</span>}
    </div></header>
    <main id="main">{children}</main>
    <footer>Support workspace · Local demo · Classification runs only on request</footer>
  </>;
}
