export default function FilterBar({ filters, options, dateRange, onChange }) {
  return (
    <section className="panel filter-bar">
      <div>
        <label htmlFor="region">Region</label>
        <select id="region" value={filters.region} onChange={(event) => onChange('region', event.target.value)}>
          <option value="">All regions</option>
          {options.regions.map((region) => (
            <option key={region} value={region}>
              {region}
            </option>
          ))}
        </select>
      </div>

      <div>
        <label htmlFor="category">Category</label>
        <select id="category" value={filters.category} onChange={(event) => onChange('category', event.target.value)}>
          <option value="">All categories</option>
          {options.categories.map((category) => (
            <option key={category} value={category}>
              {category}
            </option>
          ))}
        </select>
      </div>

      <div>
        <label htmlFor="start_date">Start date</label>
        <input
          id="start_date"
          type="date"
          min={dateRange.min_date}
          max={filters.end_date || dateRange.max_date}
          value={filters.start_date}
          onChange={(event) => onChange('start_date', event.target.value)}
        />
      </div>

      <div>
        <label htmlFor="end_date">End date</label>
        <input
          id="end_date"
          type="date"
          min={filters.start_date || dateRange.min_date}
          max={dateRange.max_date}
          value={filters.end_date}
          onChange={(event) => onChange('end_date', event.target.value)}
        />
      </div>
    </section>
  );
}

