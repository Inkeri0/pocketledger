"use client";

import type { CategorySummary } from "@/lib/types";

interface SpendChartProps {
  data: CategorySummary[];
  currency: string;
}

export function SpendChart({ data, currency }: SpendChartProps) {
  const maxTotal = Math.max(...data.map((d) => d.total), 1);

  return (
    <div className="space-y-3">
      {data.map((item) => (
        <div key={item.category_name} className="space-y-1">
          <div className="flex justify-between text-sm">
            <span className="font-medium">{item.category_name}</span>
            <span className="text-muted-foreground">
              {currency} {item.total.toFixed(2)} ({item.count} txns)
            </span>
          </div>
          <div className="h-2 rounded-full bg-muted overflow-hidden">
            <div
              className="h-full rounded-full bg-primary transition-all"
              style={{ width: `${(item.total / maxTotal) * 100}%` }}
            />
          </div>
        </div>
      ))}
      {data.length === 0 && (
        <p className="text-center text-muted-foreground py-8">No spending data yet.</p>
      )}
    </div>
  );
}
