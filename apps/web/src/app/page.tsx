import Link from "next/link";
import { Search } from "lucide-react";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";
import { POPULAR_EXTENSIONS } from "@/lib/config";

export default function HomePage() {
  return (
    <div className="space-y-10">
      <section className="mx-auto max-w-2xl space-y-5 pt-4 text-center">
        <h1 className="text-3xl font-semibold tracking-tight text-[var(--text-primary)] sm:text-4xl">
          Find a domain worth building on.
        </h1>
        <p className="text-sm text-[var(--text-muted)] sm:text-base">
          Discover available domain names across trending industries and compare
          prices from leading registrars.
        </p>

        <form action="/discover" method="get" className="flex gap-2">
          <label htmlFor="hero-search" className="visually-hidden">
            Search a domain, keyword, or startup idea
          </label>
          <div className="relative flex-1">
            <Search
              className="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-[var(--text-muted)]"
              aria-hidden="true"
            />
            <input
              id="hero-search"
              name="q"
              type="search"
              placeholder="Search a domain, keyword, or startup idea..."
              className="h-10 w-full rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] pr-3 pl-9 text-sm text-[var(--text-primary)] placeholder:text-[var(--text-muted)]"
            />
          </div>
          <Button type="submit" size="md" className="h-10 px-5">
            Search
          </Button>
        </form>

        <div
          aria-label="Extension quick filters"
          className="flex flex-wrap items-center justify-center gap-1.5"
        >
          {POPULAR_EXTENSIONS.map((ext) => (
            <Link
              key={ext}
              href={
                ext === "All"
                  ? "/discover"
                  : `/discover?tld=${encodeURIComponent(ext)}`
              }
              className="inline-flex min-h-7 items-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] px-2.5 py-1 font-mono text-xs text-[var(--text-muted)] transition-colors hover:border-[var(--border-strong)] hover:text-[var(--text-primary)]"
            >
              {ext}
            </Link>
          ))}
        </div>
      </section>

      <section aria-label="Discovery catalog status">
        <EmptyState
          title="Discovery catalog initializes in Milestone 1"
          description="Foundation services, health checks, OpenAPI client generation, and boundary guards are active. Demo domain seeding (200+ domains across 10 industries) ships in M1."
          action={
            <Link
              href="/discover"
              className="inline-flex h-9 items-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-4 text-sm font-medium text-[var(--text-primary)] hover:bg-[var(--bg-hover)]"
            >
              Open Discover shell
            </Link>
          }
        />
      </section>
    </div>
  );
}
