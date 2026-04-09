export interface Expense {
  id: string;
  user_id: string;
  amount: number;
  currency: string;
  vendor: string | null;
  description: string | null;
  category_id: string;
  category_name?: string;
  parent_category_name?: string;
  date: string;
  source: "receipt_photo" | "text_input" | "manual";
  receipt_image_url: string | null;
  ai_confidence: number | null;
  created_at: string;
}

export interface Category {
  id: string;
  name: string;
  parent_id: string | null;
  icon: string | null;
}

export interface CategoryNode extends Category {
  children: CategoryNode[];
}

export interface CategorySummary {
  category_name: string;
  parent_category_name?: string;
  total: number;
  count: number;
}

export interface MonthlySummary {
  month: string;
  total: number;
  by_category: CategorySummary[];
  expense_count: number;
}
