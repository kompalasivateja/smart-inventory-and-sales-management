import { Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Notice, Page, Table } from '../components/ui';
import { money, useFetch } from '../utils';

export default function Dashboard() {
  const { data, error } = useFetch('dashboard/', null);
  const low = useFetch('low-stock/', []);

  if (!data) return <Page title="Dashboard"><Notice error={error} message="Loading…" /></Page>;

  const metrics = [
    ['Today\'s Sales', money(data.today_sales)],
    ['Total Revenue (incl. GST)', money(data.total_revenue)],
    ['Gross Profit', money(data.gross_profit)],
    ['Stock Value (at cost)', money(data.stock_value)],
    ['Products', data.product_count],
    ['Low Stock', data.low_stock_count],
  ];

  return (
    <Page title="Dashboard" subtitle="Stock, sales and business performance at a glance.">
      <Notice error={error || low.error} />
      <section className="cards">
        {metrics.map(([label, value]) => (
          <article className="metric" key={label}><small>{label}</small><h2>{value}</h2></article>
        ))}
      </section>

      <div className="grid2">
        <section className="panel">
          <h2>Revenue, last 30 days</h2>
          <ResponsiveContainer width="100%" height={260}>
            <AreaChart data={data.daily_sales} margin={{ left: 0, right: 8 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="date" tickFormatter={(d) => d.slice(5).split('-').reverse().join('/')} fontSize={12} />
              <YAxis fontSize={12} />
              <Tooltip formatter={(v) => money(v)} />
              <Area isAnimationActive={false} dataKey="revenue" name="Revenue" stroke="#2563eb" fill="#bfdbfe" />
            </AreaChart>
          </ResponsiveContainer>
        </section>
        <section className="panel">
          <h2>Top selling products (units)</h2>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={data.top_products} layout="vertical">
              <XAxis type="number" fontSize={12} />
              <YAxis type="category" dataKey="product__name" width={150} fontSize={12} />
              <Tooltip />
              <Bar isAnimationActive={false} dataKey="units" name="Units" fill="#172554" />
            </BarChart>
          </ResponsiveContainer>
        </section>
      </div>

      <section className="panel">
        <h2>Low stock alerts</h2>
        <Table
          rows={low.data}
          empty="All products have enough stock."
          columns={[
            { header: 'SKU', cell: (p) => p.sku },
            { header: 'Product', cell: (p) => p.name },
            { header: 'In stock', cell: (p) => <span className="warn">{p.quantity}</span> },
            { header: 'Reorder level', cell: (p) => p.reorder_level },
            { header: 'Supplier', cell: (p) => p.supplier_name || '-' },
          ]}
        />
      </section>
    </Page>
  );
}
