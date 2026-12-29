import { useState } from 'react';
import { Link } from 'react-router-dom';
import api, { errorText } from '../api';
import { Notice, Page, Table } from '../components/ui';
import { money, useFetch } from '../utils';

export default function Billing() {
  const products = useFetch('products/', []);
  const [search, setSearch] = useState('');
  const [cart, setCart] = useState([]); // [{ id, qty }]
  const [customer, setCustomer] = useState('');
  const [status, setStatus] = useState({});
  const [busy, setBusy] = useState(false);

  const byId = Object.fromEntries(products.data.map((p) => [p.id, p]));
  const lines = cart.filter((l) => byId[l.id]).map((l) => ({ ...byId[l.id], qty: l.qty }));
  const subtotal = lines.reduce((sum, l) => sum + l.qty * l.selling_price, 0);
  // Round each line like the server does, so the preview matches the invoice
  const tax = lines.reduce((sum, l) => sum + Math.round(l.qty * l.selling_price * l.tax_rate + 1e-6) / 100, 0);

  const matches = products.data.filter((p) => `${p.name} ${p.sku}`.toLowerCase().includes(search.toLowerCase()));

  const setQty = (id, qty) => {
    const max = byId[id].quantity;
    const next = Math.max(0, Math.min(max, Math.floor(qty) || 0));
    setCart((c) => {
      if (next === 0) return c.filter((l) => l.id !== id);
      return c.some((l) => l.id === id)
        ? c.map((l) => (l.id === id ? { id, qty: next } : l))
        : [...c, { id, qty: next }];
    });
  };

  const checkout = async (event) => {
    event.preventDefault();
    setBusy(true);
    try {
      const { data } = await api.post('sales/checkout/', {
        customer_name: customer,
        items: lines.map((l) => ({ product: l.id, quantity: l.qty })),
      });
      setStatus({ message: `${data.invoice_number} saved. Total ${money(data.total)}.` });
      setCart([]);
      setCustomer('');
    } catch (e) {
      setStatus({ error: errorText(e) });
    } finally {
      setBusy(false);
      products.reload();
    }
  };

  return (
    <Page title="Billing" subtitle="Add items to the cart and complete the sale.">
      <Notice {...status} />
      <Notice error={products.error} />
      {status.message && <p><Link to="/sales">Download the invoice from Sales History →</Link></p>}
      <div className="grid2">
        <section className="panel">
          <h2>Products</h2>
          <input className="search" placeholder="Search by name or SKU" value={search} onChange={(e) => setSearch(e.target.value)} />
          <div className="picker">
            {matches.map((p) => {
              const inCart = cart.find((l) => l.id === p.id)?.qty || 0;
              return (
                <button key={p.id} type="button" className="pick" disabled={inCart >= p.quantity} onClick={() => setQty(p.id, inCart + 1)}>
                  <strong>{p.name}</strong>
                  <span>{money(p.selling_price)} · {p.quantity} in stock</span>
                </button>
              );
            })}
          </div>
        </section>

        <form className="panel" onSubmit={checkout}>
          <h2>Cart</h2>
          <input className="search" placeholder="Customer name (optional)" value={customer} onChange={(e) => setCustomer(e.target.value)} />
          <Table
            rows={lines}
            empty="Cart is empty. Click a product to add it."
            columns={[
              { header: 'Item', cell: (l) => l.name },
              { header: 'Qty', cell: (l) => <input className="qty" type="number" min="1" max={l.quantity} value={l.qty} onChange={(e) => setQty(l.id, Number(e.target.value))} /> },
              { header: 'Amount', cell: (l) => money(l.qty * l.selling_price) },
              { header: '', cell: (l) => <button type="button" className="small danger" onClick={() => setQty(l.id, 0)} aria-label={`Remove ${l.name}`}>✕</button> },
            ]}
          />
          <dl className="totals">
            <dt>Subtotal</dt><dd>{money(subtotal)}</dd>
            <dt>GST</dt><dd>{money(tax)}</dd>
            <dt className="grand">Total</dt><dd className="grand">{money(subtotal + tax)}</dd>
          </dl>
          <button disabled={busy || !lines.length}>Complete sale</button>
        </form>
      </div>
    </Page>
  );
}
