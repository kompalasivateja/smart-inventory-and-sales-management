import { NavLink } from 'react-router-dom';
import { logout } from '../api';

export default function Layout({ user, children }) {
  const links = [
    user.is_manager && ['/', 'Dashboard'],
    ['/billing', 'Billing'],
    ['/sales', 'Sales History'],
    ['/products', 'Products'],
    user.is_manager && ['/suppliers', 'Suppliers'],
    user.is_manager && ['/purchases', 'Purchases'],
  ].filter(Boolean);

  return (
    <div className="layout">
      <aside>
        <h2>📦 SmartStock</h2>
        <p>{user.username} · {user.is_manager ? 'Manager' : 'Cashier'}</p>
        <nav>
          {links.map(([to, label]) => <NavLink key={to} to={to} end>{label}</NavLink>)}
        </nav>
        <button onClick={logout}>Logout</button>
      </aside>
      <main className="content">{children}</main>
    </div>
  );
}
