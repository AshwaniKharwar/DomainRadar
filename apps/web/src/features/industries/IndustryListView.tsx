import { ArrowRight, Layers } from "lucide-react";
import Link from "next/link";
import { EmptyState } from "@/components/ui/empty-state";
import type { IndustrySummary } from "@/lib/api/types";
import { formatUtcTimestamp } from "@/lib/format";

interface IndustryListViewProps {
  industries: IndustrySummary[];
}

export function IndustryListView({ industries }: IndustryListViewProps) {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
          Industries
        </h1>
        <p className="mt-1 text-sm text-[var(--text-muted)]">
          Explore available domain catalogs organized by launch industry.
        </p>
      </div>

      {industries.length === 0 ? (
        <EmptyState
          title="No industries seeded yet"
          description="Run the demo seed command or verify database migrations to populate the launch industry catalog."
        />
      ) : (
        <ul className="divide-y divide-[var(--border-subtle)] rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-primary)]">
          {industries.map((ind) => (
            <li key={ind.slug}>
              <Link
                href={`/industries/${ind.slug}`}
                className="flex flex-wrap items-center justify-between gap-4 px-5 py-4 transition-colors hover:bg-[var(--bg-secondary)]"
              >
                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <Layers
                      className="h-4 w-4 text-[var(--text-muted)]"
                      aria-hidden="true"
                    />
                    <span className="text-sm font-medium text-[var(--text-primary)]">
                      {ind.name}
                    </span>
                  </div>
                  <p className="text-xs text-[var(--text-muted)]">
                    {ind.description}
                  </p>
                </div>
                <div className="flex items-center gap-4 text-xs text-[var(--text-muted)]">
                  <span>
                    <strong className="font-mono text-[var(--text-primary)]">
                      {ind.verified_domain_count}
                    </strong>{" "}
                    available
                  </span>
                  <span className="hidden sm:inline">
                    Checked {formatUtcTimestamp(ind.last_verified_at)}
                  </span>
                  <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                </div>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
