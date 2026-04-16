export default function DataTable({ rows }) {
  const pesoFormatter = new Intl.NumberFormat('en-PH', {
    style: 'currency',
    currency: 'PHP',
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });

  return (
    <section className="panel table-panel">
      <div className="panel-heading">
        <div>
          <h2>Filtered Orders</h2>
          <p>Latest records pulled from the backend API.</p>
        </div>
      </div>

      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Date</th>
              <th>Order</th>
              <th>Region</th>
              <th>Category</th>
              <th>Sales</th>
              <th>Discount</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.order_id}>
                <td>{row.order_date}</td>
                <td>{row.order_id}</td>
                <td>{row.region}</td>
                <td>{row.category}</td>
                <td>{pesoFormatter.format(row.sales_amount)}</td>
                <td>{(row.discount * 100).toFixed(1)}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

