import { useState } from 'react';
import type { Account } from '../../services/accounts';
import type { Role } from '../../services/authSession';

export function AccountRow({ user, busy, onSave }: { user: Account; busy: boolean; onSave: (role: Role, active: boolean) => void }) {
  const [role, setRole] = useState(user.role);
  const [active, setActive] = useState(user.is_active);
  return <tr><td>{user.display_name}<small className="muted">{user.email}</small></td>
    <td><label>Role for {user.display_name}<select value={role} disabled={busy} onChange={e => setRole(e.target.value as Role)}>{['CUSTOMER', 'STAFF', 'ADMIN'].map(value => <option key={value}>{value}</option>)}</select></label></td>
    <td><label><input type="checkbox" checked={active} disabled={busy} onChange={e => setActive(e.target.checked)} /> Active for {user.display_name}</label></td>
    <td><button className="secondary" disabled={busy || (role === user.role && active === user.is_active)} onClick={() => onSave(role, active)}>Save changes</button></td></tr>;
}
