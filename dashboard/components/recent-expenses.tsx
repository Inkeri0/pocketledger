import { Badge } from "@/components/ui/badge";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import type { Expense } from "@/lib/types";

interface RecentExpensesProps {
  expenses: Expense[];
}

const sourceBadgeVariant: Record<string, "default" | "secondary" | "outline"> = {
  receipt_photo: "default",
  text_input: "secondary",
  manual: "outline",
};

export function RecentExpenses({ expenses }: RecentExpensesProps) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Date</TableHead>
          <TableHead>Vendor</TableHead>
          <TableHead>Category</TableHead>
          <TableHead className="text-right">Amount</TableHead>
          <TableHead>Source</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {expenses.map((expense) => (
          <TableRow key={expense.id}>
            <TableCell>{expense.date}</TableCell>
            <TableCell>{expense.vendor || "—"}</TableCell>
            <TableCell>
              {expense.parent_category_name && (
                <span className="text-muted-foreground">
                  {expense.parent_category_name} &gt;{" "}
                </span>
              )}
              {expense.category_name || "—"}
            </TableCell>
            <TableCell className="text-right font-medium">
              {expense.currency} {Number(expense.amount).toFixed(2)}
            </TableCell>
            <TableCell>
              <Badge variant={sourceBadgeVariant[expense.source] || "outline"}>
                {expense.source.replace("_", " ")}
              </Badge>
            </TableCell>
          </TableRow>
        ))}
        {expenses.length === 0 && (
          <TableRow>
            <TableCell colSpan={5} className="text-center text-muted-foreground py-8">
              No expenses yet. Send a receipt to your Telegram bot to get started!
            </TableCell>
          </TableRow>
        )}
      </TableBody>
    </Table>
  );
}
