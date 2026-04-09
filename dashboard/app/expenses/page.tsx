import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ExpenseTable } from "@/components/expense-table";
import { getExpenses } from "@/lib/api";

export default async function ExpensesPage() {
  let expenses: any[] = [];
  try {
    expenses = await getExpenses({ limit: 100 });
  } catch {
    // API not available
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Expenses</h1>
        <p className="text-muted-foreground">All your logged expenses</p>
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Expense History</CardTitle>
        </CardHeader>
        <CardContent>
          <ExpenseTable expenses={expenses} />
        </CardContent>
      </Card>
    </div>
  );
}
