import type { ReactNode } from 'react';

export function Layout({ children }: { children: ReactNode }) {
  const dashboard = window.location.pathname === '/';
  return <>
    <a className="skip" href="#main">Skip to content</a>
    <header className="header"><div className="header-inner">
      <a href="/" className="brand"><span className="brand-mark">D</span><span>Desk<small>AI TICKET MANAGEMENT</small></span></a>
      <nav aria-label="Main navigation"><a href="/" aria-current={dashboard ? 'page' : undefined}>Dashboard</a><a href="/tickets" aria-current={!dashboard ? 'page' : undefined}>Tickets</a></nav>
      <span className="local-label">LOCAL WORKSPACE</span>
    </div></header>
    <main id="main">{children}</main>
    <footer>Support workspace · Local demo · Classification runs only on request</footer>
  </>;
}
