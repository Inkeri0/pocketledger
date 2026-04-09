import { Card, CardContent } from "@/components/ui/card";
import type { CategoryNode } from "@/lib/types";

interface CategoryTreeProps {
  categories: CategoryNode[];
}

export function CategoryTree({ categories }: CategoryTreeProps) {
  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
      {categories.map((parent) => (
        <Card key={parent.id}>
          <CardContent className="pt-6">
            <div className="flex items-center gap-2 mb-3">
              <span className="text-xl">{parent.icon}</span>
              <h3 className="font-semibold">{parent.name}</h3>
            </div>
            <ul className="space-y-1">
              {parent.children.map((child) => (
                <li key={child.id} className="flex items-center gap-2 text-sm text-muted-foreground pl-4">
                  <span>{child.icon}</span>
                  {child.name}
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
