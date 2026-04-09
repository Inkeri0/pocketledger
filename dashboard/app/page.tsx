import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { SummaryCards } from "@/components/summary-cards";
import { RecentExpenses } from "@/components/recent-expenses";
import { getExpenses, getMonthlySummary } from "@/lib/api";

export default async function DashboardPage() {
  const now = new Date();
  const year = now.getFullYear();
  const month = now.getMonth() + 1;

  let summary = { total: 0, expense_count: 0, by_category: [] as any[] };
  let expenses: any[] = [];

  try {
    [summary, expenses] = await Promise.all([
      getMonthlySummary(year, month),
      getExpenses({ limit: 10 }),
    ]);
  } catch {
    // API not available — show empty state
  }

  const topCategory = summary.by_category[0]?.category_name || null;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-muted-foreground">
          Your spending overview for {now.toLocaleString("default", { month: "long", year: "numeric" })}
        </p>
      </div>

      <SummaryCards
        total={summary.total}
        expenseCount={summary.expense_count}
        topCategory={topCategory}
        currency="EUR"
      />

      <Card>
        <CardHeader>
          <CardTitle>Recent Expenses</CardTitle>
        </CardHeader>
        <CardContent>
          <RecentExpenses expenses={expenses} />
        </CardContent>
      </Card>
    </div>
  );
}
