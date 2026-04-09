import { CategoryTree } from "@/components/category-tree";
import { getCategoryTree } from "@/lib/api";

export default async function CategoriesPage() {
  let tree: any[] = [];
  try {
    tree = await getCategoryTree();
  } catch {
    // API not available
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Categories</h1>
        <p className="text-muted-foreground">Your expense category hierarchy</p>
      </div>
      <CategoryTree categories={tree} />
    </div>
  );
}
