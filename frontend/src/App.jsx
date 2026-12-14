import { useEffect, useState } from "react";
import { API_BASE, fetchDashboard } from "./api.js";
import { BarCard, PieCard } from "./components/Charts.jsx";
import ListingsTable from "./components/ListingsTable.jsx";

// keep the biggest n items and add the rest together as "Other"
function topN(items, n) {
  if (items.length <= n) return items;
  const rest = items.slice(n).reduce((s, d) => s + d.count, 0);
  return [...items.slice(0, n), { label: "Other", count: rest }];
}

export default function App() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchDashboard().then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) {
    return (
      <main className="page">
        <div className="error-box">
          <h1>Can’t load the dashboard</h1>
          <p>{error}</p>
          <p>Check that the API is running at <code>{API_BASE}</code>:
             <code>uvicorn main:app --reload --port 8000</code> (inside the backend folder).</p>
        </div>
      </main>
    );
  }
  if (!data) return <main className="page"><p className="loading">Loading dashboard…</p></main>;

  const { summary, cities, categories, sources } = data;
  const phonePct = summary.total_listings
    ? Math.round((summary.with_phone / summary.total_listings) * 100) : 0;

  return (
    <main className="page">
      <header className="top">
        <div>
          <h1>Business listings</h1>
          <p className="lede">Collected listings grouped by city, category and source.</p>
        </div>
        <div className="total" aria-label="Total listings">
          <strong>{summary.total_listings.toLocaleString()}</strong>
          <span>businesses</span>
        </div>
      </header>

      <dl className="facts">
        <div><dt>Cities</dt><dd>{summary.cities}</dd></div>
        <div><dt>Categories</dt><dd>{summary.categories}</dd></div>
        <div><dt>Sources</dt><dd>{summary.sources}</dd></div>
        <div><dt>With phone number</dt><dd>{phonePct}%</dd></div>
      </dl>

      <div className="grid">
        <div className="span-2">
          <BarCard title="Businesses by city" note="Every city in the data, largest first" data={cities} />
        </div>
        <PieCard title="Businesses by source" note="Which directory each listing came from" data={sources} />
        <div className="span-3">
          <BarCard title="Businesses by category" note="Top 10 categories; any others are grouped as Other"
                   data={topN(categories, 10)} color="#2F8F83" />
        </div>
      </div>

      <ListingsTable />
    </main>
  );
}
