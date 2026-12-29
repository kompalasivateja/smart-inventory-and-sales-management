import { useState } from 'react';
import api from '../api';
import { Field, Notice } from '../components/ui';

export default function Login({ onLogin }) {
  const [form, setForm] = useState({ username: '', password: '' });
  const [error, setError] = useState('');

  const submit = async (event) => {
    event.preventDefault();
    try {
      const { data } = await api.post('token/', form);
      localStorage.setItem('access', data.access);
      localStorage.setItem('refresh', data.refresh);
      onLogin();
    } catch (e) {
      setError(e.response?.status === 401 ? 'Wrong username or password.' : 'Cannot reach the server.');
    }
  };

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  return (
    <main className="login">
      <form onSubmit={submit} className="panel">
        <h1>📦 Smart Inventory</h1>
        <p className="muted">Sign in to your business dashboard</p>
        <Field label="Username"><input required autoFocus value={form.username} onChange={set('username')} /></Field>
        <Field label="Password"><input required type="password" value={form.password} onChange={set('password')} /></Field>
        <button>Login</button>
        <Notice error={error} />
      </form>
    </main>
  );
}
