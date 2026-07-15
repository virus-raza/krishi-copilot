import type { LucideIcon } from "lucide-react";

interface WeatherCardProps {
  icon: LucideIcon;
  location: string;
  condition: string;
  temperature: string;
  detail: string;
}

export function WeatherCard({
  icon: Icon,
  location,
  condition,
  temperature,
  detail,
}: WeatherCardProps) {
  return (
    <section className="rounded-lg border bg-card p-4 shadow-sm">
      <div className="flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-md bg-secondary text-secondary-foreground">
            <Icon className="h-5 w-5" aria-hidden="true" />
          </div>
          <div>
            <p className="text-sm font-medium">{location}</p>
            <p className="text-xs text-muted-foreground">{condition}</p>
          </div>
        </div>
        <p className="text-2xl font-semibold">{temperature}</p>
      </div>
      <p className="mt-3 text-sm leading-5 text-muted-foreground">{detail}</p>
    </section>
  );
}
