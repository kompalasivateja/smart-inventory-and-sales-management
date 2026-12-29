import { lazy, Suspense, useEffect, useState } from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import api, { errorText, logout } from './api';
import Layout from './components/Layout';
import Billing from './pages/Billing';
import Login from './pages/Login';
import Products from './pages/Products';
import Purchases from './pages/Purchases';
import Sales from './pages/Sales';
import Suppliers from './pages/Suppliers';

// Loaded only when needed, because the chart library is large
const Dashboard = lazy(() => import('./pages/Dashboard'));

export default function App() {
  const [loggedIn, setLoggedIn] = useState(() => Boolean(localStorage.getItem('access')));
  const [user, setUser] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    const onLogout = () => { setLoggedIn(false); setUser(null); setError(''); };
    window.addEventListener('logout', onLogout);
    return () => window.removeEventListener('logout', onLogout);
  }, []);

  useEffect(() => {
    if (loggedIn) api.get('me/').then((r) => setUser(r.data)).catch((e) => setError(errorText(e)));
  }, [loggedIn]);

  if (!loggedIn) return <Login onLogin={() => setLoggedIn(true)} />;
  if (!user) {
    return (
      <main className="login">
        <div className="panel">
          <p>{error || 'Loading…'}</p>
          {error && <button onClick={logout}>Back to login</button>}
        </div>
      </main>
    );
  }

  const manager = user.is_manager;
  return (
    <Layout user={user}>
      <Routes>
        <Route path="/" element={manager ? <Suspense fallback={<p>Loading…</p>}><Dashboard /></Suspense> : <Navigate to="/billing" replace />} />
        <Route path="/billing" element={<Billing />} />
        <Route path="/sales" element={<Sales />} />
        <Route path="/products" element={<Products manager={manager} />} />
        {manager && <Route path="/suppliers" element={<Suppliers />} />}
        {manager && <Route path="/purchases" element={<Purchases />} />}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Layout>
  );
}
