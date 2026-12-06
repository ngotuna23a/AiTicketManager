import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react';

const flashKey = 'desk-success-notice';
const ToastContext = createContext<(message: string | null) => void>(() => undefined);
export const useToast = () => useContext(ToastContext);

/** Fixed application messages only: never store Ticket or provider content here. */
export function flashNotice(message: string) {
  try { sessionStorage.setItem(flashKey, message); } catch { /* Navigation still works if storage is disabled. */ }
}

export function ToastProvider({ children }: { children: ReactNode }) {
  const [notice, setNotice] = useState<{ text: string; id: number } | null>(null);
  const notify = useCallback((text: string | null) => setNotice(text ? { text, id: Date.now() } : null), []);
  useEffect(() => {
    try {
      const text = sessionStorage.getItem(flashKey);
      sessionStorage.removeItem(flashKey);
      if (text) notify(text);
    } catch { /* Success feedback is optional when storage is unavailable. */ }
  }, [notify]);
  useEffect(() => {
    if (!notice) return;
    const timer = window.setTimeout(() => setNotice(null), 6500);
    return () => window.clearTimeout(timer);
  }, [notice]);
  return <ToastContext.Provider value={notify}>{children}<div className="toast-region" aria-live="polite" aria-atomic="true">
    {notice && <div className="toast" role="status"><span>{notice.text}</span><button className="toast-dismiss" aria-label="Dismiss notification" onClick={() => setNotice(null)}>×</button></div>}
  </div></ToastContext.Provider>;
}
