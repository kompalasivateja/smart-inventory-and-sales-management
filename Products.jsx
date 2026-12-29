import { useState } from 'react';
import api, { errorText } from '../api';
import { Field, Notice, Page, Table } from '../components/ui';
import { money, useFetch } from '../utils';

const EMPTY = {
  sku: '', name: '', category: '', supplier: '', cost_price: '', selling_price: '',
  tax_rate: 0, quantity: 0, reorder_level: 5,
};

const FIELDS = [
  ['sku', 'SKU', 'text', true],
  ['name', 'Product name', 'text', true],
  ['category', 'Category', 'text', false],
  ['cost_price', 'Cost price (₹)', 'number', true],
  ['selling_price', 'Selling price (₹)', 'number', true],
  ['tax_rate', 'GST %', 'number', true],
  ['quantity', 'Quantity', 'number', true],
  ['reorder_level', 'Reorder level', 'number', true],
];

function ProductForm({ product, onDone, onCancel }) {
  const suppliers = useFetch('suppliers/', []);
  const [form, setForm] = useState(product ? { ...product, supplier: product.supplier ?? '' } : EMPTY);
  const [error, setError] = useState('');

  const submit = async (event) => {
    event.preventDefault();
    const body = { ...form, supplier: form.supplier || null };
    try {
      if (product) await api.put(`products/${product.id}/`, body);
      else await api.post('products/', body);
      onDone(product ? 'Product updated.' : 'Product added.');
    } catch (e) {
      setError(errorText(e));
    }
  };

  return (
    <form className="panel" onSubmit={submit}>
      <h2>{product ? `Edit ${product.name}` : 'Add product'}</h2>
      <Notice error={error} />
      <div className="formgrid">
        {FIELDS.map(([key, label, type, required]) => (
          <Field label={label} key={key}>
            <input
              type={type}
              required={required}
              min={type === 'number' ? 0 : undefined}
              step={key.endsWith('price') || key === 'tax_rate' ? '0.01' : undefined}
              value={form[key]}
              onChange={(e) => setForm({ ...form, [key]: e.target.value })}
            />
          </Field>
        ))}
        <Field label="Supplier">
          <select value={form.supplier} onChange={(e) => setForm({ ...form, supplier: e.target.value })}>
            <option value="">None</option>
            {suppliers.data.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
          </select>
        </Field>
      </div>
      <button>{product ? 'Save changes' : 'Add product'}</button>
      {product && <button type="button" className="secondary" onClick={onCancel}>Cancel</button>}
    </form>
  );
}

export default function Products({ manager }) {
  const [search, setSearch] = useState('');
  const { data, error, reload } = useFetch(`products/?search=${encodeURIComponent(search)}`, []);
  const [editing, setEditing] = useState(null);
  const [formKey, setFormKey] = useState(0);
  const [status, setStatus] = useState({});

  const done = (message) => {
    setStatus({ message });
    setEditing(null);
    setFormKey((k) => k + 1);
    reload();
  };

  const remove = async (product) => {
    if (!window.confirm(`Delete ${product.name}?`)) return;
    try {
      await api.delete(`products/${product.id}/`);
      done('Product deleted.');
    } catch (e) {
      setStatus({ error: errorText(e) });
    }
  };

  const columns = [
    { header: 'SKU', cell: (p) => p.sku },
    { header: 'Product', cell: (p) => p.name },
    { header: 'Category', cell: (p) => p.category || '-' },
    manager && { header: 'Cost', cell: (p) => money(p.cost_price) },
    { header: 'Price', cell: (p) => money(p.selling_price) },
    { header: 'GST', cell: (p) => `${Number(p.tax_rate)}%` },
    { header: 'Stock', cell: (p) => p.quantity },
    { header: 'Status', cell: (p) => <span className={p.is_low_stock ? 'warn' : 'good'}>{p.is_low_stock ? 'Low stock' : 'Available'}</span> },
    manager && {
      header: 'Actions',
      cell: (p) => (
        <>
          <button className="small" onClick={() => { setEditing(p); window.scrollTo(0, 0); }}>Edit</button>
          <button className="small danger" onClick={() => remove(p)}>Delete</button>
        </>
      ),
    },
  ].filter(Boolean);

  return (
    <Page title="Products" subtitle="Your catalogue and current stock.">
      <Notice {...status} />
      <Notice error={error} />
      {manager && (
        <ProductForm key={editing?.id ?? `new-${formKey}`} product={editing} onDone={done} onCancel={() => setEditing(null)} />
      )}
      <section className="panel">
        <input className="search" placeholder="Search by name, SKU or category" value={search} onChange={(e) => setSearch(e.target.value)} />
        <Table rows={data} columns={columns} empty="No products found." />
      </section>
    </Page>
  );
}
