export function Page({ title, subtitle, children }) {
  return (
    <>
      <header>
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </header>
      {children}
    </>
  );
}

export function Notice({ message, error }) {
  if (error) return <div className="notice error" role="alert">{error}</div>;
  if (message) return <div className="notice" role="status">{message}</div>;
  return null;
}

export function Field({ label, children }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
    </label>
  );
}

export function Table({ columns, rows, empty = 'No records yet.' }) {
  if (!rows.length) return <p className="muted">{empty}</p>;
  return (
    <div className="tablewrap">
      <table>
        <thead>
          <tr>{columns.map((c) => <th key={c.header}>{c.header}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id}>{columns.map((c) => <td key={c.header}>{c.cell(row)}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
