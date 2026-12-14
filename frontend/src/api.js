// All calls to the FastAPI backend live here.
const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function get(path) {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) throw new Error(`API returned ${res.status} for ${path}`);
  return res.json();
}

export async function fetchDashboard() {
  const [summary, cities, categories, sources] = await Promise.all([
    get("/api/dashboard/summary"),
    get("/api/dashboard/city-wise"),
    get("/api/dashboard/category-wise"),
    get("/api/dashboard/source-wise"),
  ]);
  return { summary, cities, categories, sources };
}

export function fetchListings({ search, page, pageSize }) {
  const q = new URLSearchParams({ search: search || "", page, page_size: pageSize });
  return get(`/api/listings?${q}`);
}

export const API_BASE = BASE;
