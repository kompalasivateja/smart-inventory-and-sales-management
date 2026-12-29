import { useState } from 'react';
import api, { errorText } from '../api';
import { Field, Notice, Page, Table } from '../components/ui';
import { useFetch } from '../utils';

const EMPTY = { name: '', contact_person: '', phone: '', email: '', address: '' };

export default function Suppliers() {
  const { data, error, reload } = useFetch('suppliers/', []);
  const [form, setForm] = useState(EMPTY);
  const [status, setStatus] = useState({});

  const run = async (request, message) => {
    try {
      await request();
      setStatus({ message });
      reload();
      return true;
    } catch (e) {
      setStatus({ error: errorText(e) });
      return false;
    }
  };

  const submit = async (event) => {
    event.preventDefault();
    const save = () => (form.id ? api.put(`suppliers/${form.id}/`, form) : api.post('suppliers/', form));
    if (await run(save, 'Supplier saved.')) setForm(EMPTY);
  };

  const remove = (s) => {
    if (window.confirm(`Delete ${s.name}?`)) run(() => api.delete(`suppliers/${s.id}/`), 'Supplier deleted.');
  };

  return (
    <Page title="Suppliers" subtitle="The people you buy from.">
      <Notice {...status} />
      <Notice error={error} />
      <form className="panel" onSubmit={submit}>
        <h2>{form.id ? 'Edit supplier' : 'Add supplier'}</h2>
        <div className="formgrid">
          {Object.keys(EMPTY).map((key) => (
            <Field key={key} label={key.replace('_', ' ')}>
              <input type={key === 'email' ? 'email' : 'text'} required={key === 'name'} value={form[key]}
                onChange={(e) => setForm({ ...form, [key]: e.target.value })} />
            </Field>
          ))}
        </div>
        <button>{form.id ? 'Save changes' : 'Add supplier'}</button>
        {form.id && <button type="button" className="secondary" onClick={() => setForm(EMPTY)}>Cancel</button>}
      </form>
      <section className="panel">
        <Table
          rows={data}
          columns={[
            { header: 'Name', cell: (s) => s.name },
            { header: 'Contact', cell: (s) => s.contact_person || '-' },
            { header: 'Phone', cell: (s) => s.phone || '-' },
            { header: 'Email', cell: (s) => s.email || '-' },
            {
              header: 'Actions',
              cell: (s) => (
                <>
                  <button className="small" onClick={() => { setForm(s); window.scrollTo(0, 0); }}>Edit</button>
                  <button className="small danger" onClick={() => remove(s)}>Delete</button>
                </>
              ),
            },
          ]}
        />
      </section>
    </Page>
  );
}
