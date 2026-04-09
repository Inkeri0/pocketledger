"use client";

import { useState } from "react";
import { Input } from "@/components/ui/input";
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

interface ExpenseTableProps {
  expenses: Expense[];
}

export function ExpenseTable({ expenses }: ExpenseTableProps) {
  const [search, setSearch] = useState("");

  const filtered = expenses.filter((e) => {
    const term = search.toLowerCase();
    return (
      (e.vendor?.toLowerCase().includes(term) ?? false) ||
      (e.description?.toLowerCase().includes(term) ?? false) ||
      (e.category_name?.toLowerCase().includes(term) ?? false)
    );
  });

  return (
    <div className="space-y-4">
      <Input
        placeholder="Search by vendor, description, or category..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        className="max-w-sm"
      />
      <Table>
        <TableHeader>
          <TableRow>
            <TableHead>Date</TableHead>
            <TableHead>Vendor</TableHead>
            <TableHead>Description</TableHead>
            <TableHead>Category</TableHead>
            <TableHead className="text-right">Amount</TableHead>
            <TableHead>Source</TableHead>
            <TableHead>Confidence</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {filtered.map((expense) => (
            <TableRow key={expense.id}>
              <TableCell>{expense.date}</TableCell>
              <TableCell className="font-medium">{expense.vendor || "—"}</TableCell>
              <TableCell className="text-muted-foreground">{expense.description || "—"}</TableCell>
              <TableCell>
                {expense.parent_category_name && (
                  <span className="text-muted-foreground">{expense.parent_category_name} &gt; </span>
                )}
                {expense.category_name || "—"}
              </TableCell>
              <TableCell className="text-right font-medium">
                {expense.currency} {Number(expense.amount).toFixed(2)}
              </TableCell>
              <TableCell>
                <Badge variant="outline">{expense.source.replace("_", " ")}</Badge>
              </TableCell>
              <TableCell>
                {expense.ai_confidence !== null
                  ? `${(expense.ai_confidence * 100).toFixed(0)}%`
                  : "—"}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}
