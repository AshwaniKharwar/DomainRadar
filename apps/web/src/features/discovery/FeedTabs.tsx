"use client";

import Link from "next/link";
import { usePathname, useSearchParams } from "next/navigation";
import { cn } from "@/lib/utils";

export const M1_TABS = [
  { id: "todays_picks", label: "Today's Picks" },
  { id: "top_rated", label: "Top Rated" },
  { id: "recently_added", label: "Recently Added" },
  { id: "short", label: "Short Domains" },
  { id: "budget", label: "Budget Friendly" },
] as const;

interface FeedTabsProps {
  activeTab: string;
}

export function FeedTabs({ activeTab }: FeedTabsProps) {
  const pathname = usePathname();
  const searchParams = useSearchParams();

  function buildHref(tabId: string) {
    const params = new URLSearchParams(searchParams.toString());
    params.set("tab", tabId);
    params.delete("cursor");
    if (tabId === "recently_added" && !params.has("sort")) {
      params.set("sort", "recent_desc");
    } else if (tabId === "short" && !params.has("sort")) {
      params.set("sort", "length_asc");
    } else if (tabId === "budget" && !params.has("sort")) {
      params.set("sort", "reg_price_asc");
    }
    return `${pathname}?${params.toString()}`;
  }

  return (
    <div
      role="navigation"
      aria-label="Discovery feed views"
      className="flex flex-wrap items-center gap-1 border-b border-[var(--border-subtle)] pb-2"
    >
      {M1_TABS.map((tab) => {
        const isCurrent = activeTab === tab.id;
        return (
          <Link
            key={tab.id}
            href={buildHref(tab.id)}
            aria-current={isCurrent ? "page" : undefined}
            className={cn(
              "inline-flex min-h-8 items-center rounded-[var(--radius-sm)] px-3 py-1.5 text-sm transition-colors",
              isCurrent
                ? "border border-[var(--border-subtle)] bg-[var(--bg-secondary)] font-medium text-[var(--text-primary)] underline decoration-[var(--accent-primary)] decoration-2 underline-offset-4"
                : "text-[var(--text-muted)] hover:bg-[var(--bg-secondary)] hover:text-[var(--text-primary)]",
            )}
          >
            {tab.label}
          </Link>
        );
      })}
    </div>
  );
}
