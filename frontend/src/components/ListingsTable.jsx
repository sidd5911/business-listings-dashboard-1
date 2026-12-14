import { useEffect, useState } from "react";
import { fetchListings } from "../api.js";

const PAGE_SIZE = 8;

export default function ListingsTable() {
  const [search, setSearch] = useState("");
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  // wait 300 ms after typing stops before asking the API
  useEffect(() => {
    const t = setTimeout(() => { setQuery(search.trim()); setPage(1); }, 300);
    return () => clearTimeout(t);
  }, [search]);

  useEffect(() => {
    let live = true;
    fetchListings({ search: query, page, pageSize: PAGE_SIZE })
      .then((d) => { if (live) { setData(d); setError(""); } })
      .catch((e) => live && setError(e.message));
    return () => { live = false; };
  }, [query, page]);

  const pages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;

  return (
    <section className="card table-card">
      <header className="card-head row">
        <div>
          <h2>Browse listings</h2>
          <p>{data ? `${data.total.toLocaleString()} matching businesses` : "Loading…"}</p>
        </div>
        <input type="search" value={search} onChange={(e) => setSearch(e.target.value)}
               placeholder="Search name, category or city" aria-label="Search listings" />
      </header>

      {error && <p className="error-inline">{error}</p>}

      <div className="table-wrap">
        <table>
          <thead>
            <tr><th>Business</th><th>Category</th><th>City</th><th>Phone</th><th>Source</th></tr>
          </thead>
          <tbody>
            {data?.items.map((r) => (
              <tr key={r.id}>
                <td><strong>{r.business_name}</strong><span className="sub">{r.address}</span></td>
                <td>{r.category}</td>
                <td>{r.city}</td>
                <td>{r.phone || "—"}</td>
                <td>{r.source}</td>
              </tr>
            ))}
            {data && data.items.length === 0 && (
              <tr><td colSpan="5" className="empty">No listings match “{query}”. Try a city or category name.</td></tr>
            )}
          </tbody>
        </table>
      </div>

      <footer className="pager">
        <button onClick={() => setPage((p) => p - 1)} disabled={page <= 1}>Previous</button>
        <span>Page {page} of {pages}</span>
        <button onClick={() => setPage((p) => p + 1)} disabled={page >= pages}>Next</button>
      </footer>
    </section>
  );
}
