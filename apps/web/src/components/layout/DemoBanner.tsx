import { Badge } from "@/components/ui/badge";

interface DemoBannerProps {
  visible: boolean;
}

export function DemoBanner({ visible }: DemoBannerProps) {
  if (!visible) {
    return null;
  }

  return (
    <div
      role="note"
      aria-label="Demo mode notice"
      className="border-b border-[var(--border-subtle)] bg-[var(--bg-secondary)]"
    >
      <div className="mx-auto flex max-w-[var(--max-content-width)] items-center justify-between gap-3 px-4 py-1.5 text-xs text-[var(--text-muted)] sm:px-6">
        <div className="flex items-center gap-2">
          <Badge variant="accent">Demo data</Badge>
          <span>
            Running in demo mode. Availability, prices, and scores are sample
            data—never live registrar quotes.
          </span>
        </div>
      </div>
    </div>
  );
}
