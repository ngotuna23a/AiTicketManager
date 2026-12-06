import { useCallback, useEffect, useRef, useState, type DependencyList } from 'react';
import { message } from '../services/api';

/** Shared read-only loading, cancellation and retry; never runs mutations/AI. */
export function useResource<T>(loader: (signal: AbortSignal) => Promise<T>, dependencies: DependencyList = [], refreshOnFocus = true) {
  const currentLoader = useRef(loader);
  currentLoader.current = loader;
  const pending = useRef<AbortController | null>(null);
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const reload = useCallback(async () => {
    pending.current?.abort();
    const controller = new AbortController();
    pending.current = controller;
    setLoading(true); setError(''); setData(null);
    try {
      const result = await currentLoader.current(controller.signal);
      if (!controller.signal.aborted) setData(result);
    } catch (e) {
      if (!controller.signal.aborted) setError(message(e));
    } finally {
      if (!controller.signal.aborted) setLoading(false);
    }
  }, []);
  useEffect(() => {
    void reload();
    return () => pending.current?.abort();
  }, [reload, ...dependencies]);
  useEffect(() => {
    if (!refreshOnFocus) return;
    const refresh = () => { if (document.visibilityState === 'visible') void reload(); };
    window.addEventListener('focus', refresh);
    document.addEventListener('visibilitychange', refresh);
    return () => { window.removeEventListener('focus', refresh); document.removeEventListener('visibilitychange', refresh); };
  }, [reload, refreshOnFocus]);
  return { data, setData, error, loading, reload };
}
