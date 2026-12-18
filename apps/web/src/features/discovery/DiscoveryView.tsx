import Link from "next/link";
import { EmptyState } from "@/components/ui/empty-state";
import type {
  FeedPage,
  IndustrySummary,
  RegistrarSummary,
} from "@/lib/api/types";
import { DomainFeedTable } from "./DomainFeedTable";
import { FeedTabs } from "./FeedTabs";
import { FilterPanel } from "./FilterPanel";

interface DiscoveryViewProps {
  activeTab: string;
  page: FeedPage | null;
  industries: IndustrySummary[];
  registrars: RegistrarSummary[];
  appMode: "demo" | "live";
}

export function DiscoveryView({
  activeTab,
  page,
  industries,
  registrars,
  appMode,
}: DiscoveryViewProps) {
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
            Discover Domains
          </h1>
          <p className="mt-1 text-sm text-[var(--text-muted)]">
            Standard-priced available domains by default. Rankings never depend
            on affiliate commissions.{" "}
            <Link
              href="/affiliate-disclosure"
              className="text-[var(--accent-primary)] underline underline-offset-2"
            >
              Affiliate disclosure
            </Link>
            .
          </p>
        </div>
      </div>

      <FeedTabs activeTab={activeTab} />

      <FilterPanel industries={industries} registrars={registrars} />

      {page === null ? (
        <EmptyState
          title="Unable to load discovery feed"
          description="The catalog API did not respond. Please retry in a moment."
        />
      ) : (
        <DomainFeedTable page={page} appMode={appMode} />
      )}
    </div>
  );
}
