// HTTP IDs remain signed-64 JSON numbers. Keep exact decimal strings in React.
const maxId = 9223372036854775807n;

export function ticketId(value: string): string {
  if (!/^\d+$/.test(value) || value.length > 32) throw new Error('Invalid ticket identifier.');
  const id = BigInt(value);
  if (id < 1n || id > maxId) throw new Error('Invalid ticket identifier.');
  return id.toString();
}

export function parseTicketJSON(text: string): unknown {
  return JSON.parse(text, (key: string, value: unknown, context?: { source?: string }) => {
    if (key !== 'id') return value;
    if (typeof value !== 'number' || !Number.isInteger(value)) throw new Error('Invalid ticket identifier.');
    const source = context?.source;
    if (source !== undefined) {
      if (!/^[1-9]\d*$/.test(source)) throw new Error('Invalid ticket identifier.');
      return ticketId(source);
    }
    if (!Number.isSafeInteger(value)) throw new Error('Update your browser to open this ticket safely.');
    return ticketId(String(value));
  });
}
