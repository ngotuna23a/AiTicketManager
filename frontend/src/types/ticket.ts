export const statuses = ['OPEN', 'IN_PROGRESS', 'RESOLVED'] as const;
export const priorities = ['LOW', 'MEDIUM', 'HIGH'] as const;
export const categories = ['TECHNICAL', 'BILLING', 'ACCOUNT', 'OTHER'] as const;
export type Status = typeof statuses[number];
export type Priority = typeof priorities[number];
export type Category = typeof categories[number];
export type Mode = 'MOCK' | 'GEMINI' | 'CLAUDE' | 'UNAVAILABLE';
export interface Ticket {
  id: string; title: string; description: string; status: Status; priority: Priority;
  owner_id?: string; version?: number;
  category: Category | null; summary: string | null; classification_source: 'MOCK' | 'GEMINI' | 'CLAUDE' | null;
  classified_at: string | null; created_at: string; updated_at: string;
}
export interface TicketCreate { title: string; description: string }
export interface TicketPage { tickets: Ticket[]; total: number; page: number; pageSize: number }
export interface TicketPatch extends Partial<TicketCreate> { status?: Status; priority?: Priority; category?: Category | null }
export interface Stats { total: number; by_status: Record<Status, number>; by_priority: Record<Priority, number> }
export const label = (value: string) => value.replaceAll('_', ' ').toLowerCase().replace(/^./, (s) => s.toUpperCase());
export const modeLabel = (mode: Mode) => mode === 'MOCK' ? 'Mock/Demo' : mode === 'GEMINI' ? 'Gemini' : mode === 'CLAUDE' ? 'Claude Haiku 5.5' : 'Unavailable';
