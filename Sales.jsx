import { useState } from 'react';
import api from '../api';
import { Notice, Page, Table } from '../components/ui';
import { dateTime, money, useFetch } from '../utils';

export default function Sales() {
  const { data, error } = useFetch('sales/', []);
  const [failed, setFailed] = useState('');

  // The invoice needs the login token, so fetch it first and then save the file
  const download = async (sale) => {
    try {
      const response = await api.get(`sales/${sale.id}/invoice/`, { responseType: 'blob' });
      const url = URL.createObjectURL(response.data);
      const link = document.createElement('a');
      link.href = url;
      link.download = `${sale.invoice_number}.pdf`;
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      setFailed('');
    } catch {
      setFailed('Could not download the invoice.');
    }
  };

  return (
    <Page title="Sales History" subtitle="All bills, newest first.">
      <Notice error={error || failed} />
      <section className="panel">
        <Table
          rows={data}
          empty="No sales yet."
          columns={[
            { header: 'Invoice', cell: (s) => s.invoice_number },
            { header: 'Date', cell: (s) => dateTime(s.created_at) },
            { header: 'Customer', cell: (s) => s.customer_name || 'Walk-in' },
            { header: 'Items', cell: (s) => s.items.reduce((n, i) => n + i.quantity, 0) },
            { header: 'GST', cell: (s) => money(s.tax_total) },
            { header: 'Total', cell: (s) => money(s.total) },
            { header: 'PDF', cell: (s) => <button className="small" onClick={() => download(s)}>Download</button> },
          ]}
        />
      </section>
    </Page>
  );
}
