import { Layout } from './components/layout/Layout';
import { ToastProvider } from './components/layout/Toast';
import { DashboardPage } from './pages/DashboardPage';
import { TicketDetailPage } from './pages/TicketDetailPage';
import { TicketListPage } from './pages/TicketListPage';

export default function App() {
  const path = window.location.pathname.replace(/\/$/, '') || '/';
  const detail = /^\/tickets\/(\d+)$/.exec(path);
  return <ToastProvider><Layout>{path === '/' ? <DashboardPage /> : path === '/tickets' ? <TicketListPage /> : detail ? <TicketDetailPage id={Number(detail[1])} /> : <><h1>Page not found</h1><a href="/tickets">Go to tickets</a></>}</Layout></ToastProvider>;
}
