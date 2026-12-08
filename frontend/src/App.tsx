import { Layout } from './components/layout/Layout';
import { ToastProvider } from './components/layout/Toast';
import { DashboardPage } from './pages/DashboardPage';
import { TicketDetailPage } from './pages/TicketDetailPage';
import { TicketListPage } from './pages/TicketListPage';
import { ticketId } from './services/ticketId';
import { isV2 } from './services/session';
import { V2App } from './V2App';

function LegacyApp() {
  const path = window.location.pathname.replace(/\/$/, '') || '/';
  const detail = /^\/tickets\/(\d+)$/.exec(path);
  let id: string | undefined;
  try { if (detail) id = ticketId(detail[1]); } catch { /* Invalid URL uses the not-found screen. */ }
  return <ToastProvider><Layout>{path === '/' ? <DashboardPage /> : path === '/tickets' ? <TicketListPage /> : id ? <TicketDetailPage id={id} /> : <><h1>Page not found</h1><a href="/tickets">Go to tickets</a></>}</Layout></ToastProvider>;
}

export default function App() { return isV2 ? <V2App /> : <LegacyApp />; }
