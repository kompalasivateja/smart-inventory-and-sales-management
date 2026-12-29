import { useState } from 'react';
import api, { errorText } from '../api';
import { Field, Notice, Page, Table } from '../components/ui';
import { dateTime, money, useFetch } from '../utils';

const EMPTY = { supplier: '', product: '', quantity: 1, unit_cost: '' };

export default function Purchases() {
  const orders = useFetch('purchases/', []);
  const suppliers = useFetch('suppliers/', []);
  const products = useFetch('products/', []);
  const [form, setForm] = useState(EMPTY);
  const [status, setStatus] = useState({});

  const run = async (url, body, message) => {
    try {
      await api.post(url, body);
      setStatus({ message });
      orders.reload();
      return true;
    } catch (e) {
      setStatus({ error: errorText(e) });
      return false;
    }
  };

  const submit = async (event) => {
    event.preventDefault();
    if (await run('purchases/', form, 'Purchase order created.')) setForm(EMPTY);
  };

  const pickProduct = (id) => {
    const p = products.data.find((x) => String(x.id) === id);
    setForm({ ...form, product: id, unit_cost: p?.cost_price ?? '', supplier: p?.supplier ?? form.supplier });
  };

  return (
    <Page title="Purchases" subtitle="Order stock. Quantities are added when you mark an order as received.">
      <Notice {...status} />
      <Notice error={orders.error} />
      <form className="panel" onSubmit={submit}>
        <h2>New purchase order</h2>
        <div className="formgrid">
          <Field label="Product">
            <select required value={form.product} onChange={(e) => pickProduct(e.target.value)}>
              <option value="">Select product</option>
              {products.data.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
          </Field>
          <Field label="Supplier">
            <select required value={form.supplier} onChange={(e) => setForm({ ...form, supplier: e.target.value })}>
              <option value="">Select supplier</option>
              {suppliers.data.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          </Field>
          <Field label="Quantity">
            <input type="number" min="1" required value={form.quantity} onChange={(e) => setForm({ ...form, quantity: e.target.value })} />
          </Field>
          <Field label="Unit cost (₹)">
            <input type="number" min="0" step="0.01" required value={form.unit_cost} onChange={(e) => setForm({ ...form, unit_cost: e.target.value })} />
          </Field>
        </div>
        <button>Create order</button>
      </form>
      <section className="panel">
        <Table
          rows={orders.data}
          empty="No purchase orders yet."
          columns={[
            { header: 'PO', cell: (o) => `#${o.id}` },
            { header: 'Date', cell: (o) => dateTime(o.created_at) },
            { header: 'Product', cell: (o) => o.product_name },
            { header: 'Supplier', cell: (o) => o.supplier_name },
            { header: 'Qty', cell: (o) => o.quantity },
            { header: 'Total', cell: (o) => money(o.total) },
            { header: 'Status', cell: (o) => <span className={o.status === 'RECEIVED' ? 'good' : o.status === 'OPEN' ? 'warn' : 'muted'}>{o.status}</span> },
            {
              header: 'Actions',
              cell: (o) => o.status === 'OPEN' && (
                <>
                  <button className="small" onClick={() => run(`purchases/${o.id}/receive/`, {}, 'Stock received.')}>Receive</button>
                  <button className="small danger" onClick={() => window.confirm(`Cancel order #${o.id}?`) && run(`purchases/${o.id}/cancel/`, {}, 'Order cancelled.')}>Cancel</button>
                </>
              ),
            },
          ]}
        />
      </section>
    </Page>
  );
}
