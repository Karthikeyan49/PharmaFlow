import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

export function StatusBadge({ status }: { status: string }) {
  return (
    <Badge
      className={cn(
        "capitalize",
        status === "completed" && "border-emerald-200 bg-emerald-50 text-emerald-700",
        status === "failed" && "border-red-200 bg-red-50 text-red-700",
        status === "processing" && "border-amber-200 bg-amber-50 text-amber-700",
        status === "pending" && "border-slate-200 bg-slate-50 text-slate-700"
      )}
    >
      {status}
    </Badge>
  );
}
