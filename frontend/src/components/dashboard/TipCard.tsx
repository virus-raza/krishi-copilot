import { Sprout } from "lucide-react";

interface TipCardProps {
  title: string;
  body: string;
}

export function TipCard({ title, body }: TipCardProps) {
  return (
    <section className="rounded-lg border border-accent/70 bg-accent/55 p-4 text-accent-foreground">
      <div className="flex gap-3">
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-md bg-background/80">
          <Sprout className="h-5 w-5" aria-hidden="true" />
        </div>
        <div>
          <h2 className="font-semibold">{title}</h2>
          <p className="mt-1 text-sm leading-6">{body}</p>
        </div>
      </div>
    </section>
  );
}
