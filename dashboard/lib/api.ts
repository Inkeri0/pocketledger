const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const USER_ID = process.env.NEXT_PUBLIC_USER_ID || "";

async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "x-user-id": USER_ID,
      ...options?.headers,
    },
    cache: "no-store",
  });
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`);
  }
  return res.json();
}

export async function getExpenses(params?: {
  start_date?: string;
  end_date?: string;
  category_id?: string;
  limit?: number;
  offset?: number;
}) {
  const query = new URLSearchParams();
  if (params) {
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined) query.set(k, String(v));
    });
  }
  const qs = query.toString();
  return apiFetch<any[]>(`/api/expenses/${qs ? `?${qs}` : ""}`);
}

export async function getCategories() {
  return apiFetch<any[]>("/api/categories/");
}

export async function getCategoryTree() {
  return apiFetch<any[]>("/api/categories/tree");
}

export async function getMonthlySummary(year: number, month: number) {
  return apiFetch<any>(`/api/summaries/monthly?year=${year}&month=${month}`);
}
