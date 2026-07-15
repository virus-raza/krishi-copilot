import type { LucideIcon } from "lucide-react";

interface MetricTileProps {
  icon: LucideIcon;
  label: string;
  value: string;
}

export function MetricTile({ icon: Icon, label, value }: MetricTileProps) {
  return (
    <div className="min-h-24 rounded-lg border bg-card p-3 shadow-sm">
      <Icon className="h-4 w-4 text-primary" aria-hidden="true" />
      <p className="mt-3 text-lg font-semibold leading-none">{value}</p>
      <p className="mt-2 text-xs leading-4 text-muted-foreground">{label}</p>
    </div>
  );
}
