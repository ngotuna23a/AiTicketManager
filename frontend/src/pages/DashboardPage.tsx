import { useResource } from '../hooks/useResource';
import { api } from '../services/api';
import { label, priorities, statuses } from '../types/ticket';
import { isV2, ticketListPath } from '../services/session';

export function DashboardPage() {
  const listPath = ticketListPath();
  const { data: stats, error, loading, reload } = useResource(signal => api.stats(signal));
  const resolutionRate = stats && stats.total ? Math.round(stats.by_status.RESOLVED / stats.total * 1000) / 10 : 0;
  return <>
    <p className="eyebrow">WORKSPACE OVERVIEW</p>
    <div className="page-heading"><div><h1>Support dashboard</h1><p className="muted">A clear view of every request that needs your attention.</p></div><div className="actions"><button className="secondary" onClick={() => void reload()} disabled={loading}>Refresh</button><a className="button" href={listPath}>View tickets →</a></div></div>
    {error ? <div role="alert" className="error">{error} <button className="secondary" onClick={() => void reload()}>Retry</button></div> : loading ? <p role="status">Loading dashboard…</p> : stats && <>
      <div className="stats-grid"><div className="card metric total"><span>Total tickets</span><strong>{stats.total}</strong><small>Across your workspace</small></div>{statuses.map(s => <a className="card metric" key={s} href={`${listPath}?status=${s}`}><span><i className={`dot ${s}`} />{label(s)}</span><strong>{stats.by_status[s]}</strong><small>View tickets →</small></a>)}</div>
      <div className="insights-grid">
        <section className="card insight"><span className="eyebrow">RESOLUTION RATE</span><strong data-testid="resolution-rate">{resolutionRate}%</strong><p className="muted">{stats.by_status.RESOLVED} resolved out of {stats.total} tickets</p><progress aria-label="Resolution rate" max={100} value={resolutionRate} /></section>
        <a href="/tickets?priority=HIGH" className="card insight"><span className="eyebrow">HIGH-PRIORITY TICKETS</span><strong data-testid="high-priority-count">{stats.by_priority.HIGH}</strong><p className="muted">Across all statuses · review high-priority requests →</p></a>
      </div>
      <section className="card"><div className="section-heading"><div><p className="eyebrow">STATUS DISTRIBUTION</p><h2>Workload at a glance</h2></div><span className="muted">Live database counts</span></div>
        <div className="status-chart" role="group" aria-label="Tickets by status">{statuses.map(s => <div className="chart-row" key={s}><a href={`${listPath}?status=${s}`}>{label(s)}</a><progress className={s} max={Math.max(1, stats.total)} value={stats.by_status[s]} aria-label={`${label(s)} tickets`} /><span>{stats.by_status[s]}</span></div>)}</div>
      </section>
      <section className="card"><div className="section-heading"><div><p className="eyebrow">PRIORITY BREAKDOWN</p><h2>Where to focus</h2></div><span className="muted">{stats.total} total</span></div><div className="priority-grid">{priorities.map(p => <a className="priority-item" key={p} href={`${listPath}?priority=${p}`}><span className={`badge ${p}`}>{label(p)}</span><strong>{stats.by_priority[p]}</strong><span className="muted">tickets →</span></a>)}</div></section>
      {stats.total === 0 && <div className="empty"><h2>Your workspace is ready</h2><p>{isV2 ? "Customer requests will appear here when they arrive." : "Create your first ticket to start tracking requests."}</p><a href={listPath} className="button">{isV2 ? "View ticket queue" : "Create a ticket"}</a></div>}
      <aside className="note"><strong>AI assistance, on your terms.</strong><p>Open a ticket and select Classify to generate a category, priority and summary. Review and edit the category or priority before continuing your workflow. The backend reports the active provider mode.</p></aside>
    </>}
  </>;
}
