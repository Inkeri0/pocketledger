import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { SpendChart } from "@/components/spend-chart";
import { getMonthlySummary } from "@/lib/api";

export default async function TrendsPage() {
  const now = new Date();
  const year = now.getFullYear();
  const month = now.getMonth() + 1;

  let summary = { total: 0, expense_count: 0, by_category: [] as any[], month: "" };
  try {
    summary = await getMonthlySummary(year, month);
  } catch {
    // API not available
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Trends</h1>
        <p className="text-muted-foreground">Spending breakdown and patterns</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>This Month by Category</CardTitle>
          </CardHeader>
          <CardContent>
            <SpendChart data={summary.by_category} currency="EUR" />
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Monthly Total</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col items-center justify-center py-8">
              <div className="text-4xl font-bold">EUR {summary.total.toFixed(2)}</div>
              <div className="text-muted-foreground mt-2">
                {summary.expense_count} transactions in {summary.month || "this month"}
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
