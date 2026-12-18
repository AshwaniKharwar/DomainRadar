"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Bookmark, Menu, X } from "lucide-react";
import { useId, useState } from "react";
import { cn } from "@/lib/utils";
import { DemoBanner } from "./DemoBanner";

interface SiteHeaderProps {
  appName: string;
  appMode: "demo" | "live";
  hasTrending: boolean;
  hasAuctions: boolean;
}

interface NavItem {
  href: string;
  label: string;
}

export function SiteHeader({
  appName,
  appMode,
  hasTrending,
  hasAuctions,
}: SiteHeaderProps) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const menuId = useId();
  const currencyId = useId();

  const navItems: NavItem[] = [
    { href: "/discover", label: "Discover" },
    { href: "/industries", label: "Industries" },
    ...(hasTrending ? [{ href: "/trending", label: "Trending" }] : []),
    { href: "/compare", label: "Price Comparison" },
    { href: "/generate", label: "AI Generator" },
    ...(hasAuctions ? [{ href: "/auctions", label: "Auctions" }] : []),
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-[var(--border-subtle)] bg-[var(--bg-primary)]">
      <a href="#main-content" className="skip-link visually-hidden">
        Skip to main content
      </a>
      <DemoBanner visible={appMode === "demo"} />
      <div className="mx-auto flex h-14 max-w-[var(--max-content-width)] items-center justify-between gap-4 px-4 sm:px-6">
        <div className="flex items-center gap-6">
          <Link
            href="/"
            className="text-sm font-semibold tracking-tight text-[var(--text-primary)]"
          >
            {appName}
          </Link>

          <nav aria-label="Primary" className="hidden md:block">
            <ul className="flex items-center gap-1">
              {navItems.map((item) => {
                const isActive =
                  pathname === item.href ||
                  pathname.startsWith(`${item.href}/`);
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      aria-current={isActive ? "page" : undefined}
                      className={cn(
                        "inline-flex min-h-9 items-center rounded-[var(--radius-sm)] px-3 py-1.5 text-sm transition-colors",
                        isActive
                          ? "font-medium text-[var(--text-primary)] underline decoration-[var(--accent-primary)] decoration-2 underline-offset-4"
                          : "text-[var(--text-muted)] hover:bg-[var(--bg-secondary)] hover:text-[var(--text-primary)]",
                      )}
                    >
                      {item.label}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </nav>
        </div>

        <div className="flex items-center gap-2">
          <div className="hidden items-center gap-2 sm:flex">
            <label htmlFor={currencyId} className="visually-hidden">
              Display currency
            </label>
            <select
              id={currencyId}
              defaultValue="USD"
              aria-label="Display currency"
              className="h-8 rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-primary)] px-2 text-xs text-[var(--text-primary)]"
            >
              <option value="USD">USD ($)</option>
            </select>

            <Link
              href="/saved"
              aria-current={pathname === "/saved" ? "page" : undefined}
              className={cn(
                "inline-flex min-h-8 items-center gap-1.5 rounded-[var(--radius-sm)] border border-[var(--border-subtle)] px-2.5 text-xs font-medium transition-colors",
                pathname === "/saved"
                  ? "border-[var(--accent-primary)] text-[var(--text-primary)]"
                  : "text-[var(--text-muted)] hover:bg-[var(--bg-secondary)] hover:text-[var(--text-primary)]",
              )}
            >
              <Bookmark className="h-3.5 w-3.5" aria-hidden="true" />
              <span>Saved</span>
            </Link>

            <button
              type="button"
              disabled
              title="Sign in arrives in Milestone 4"
              className="inline-flex min-h-8 items-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] px-3 text-xs font-medium text-[var(--text-muted)] opacity-70"
            >
              Sign in
            </button>
          </div>

          <button
            type="button"
            className="inline-flex min-h-9 min-w-9 items-center justify-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] text-[var(--text-primary)] md:hidden"
            aria-expanded={mobileOpen}
            aria-controls={menuId}
            aria-label={mobileOpen ? "Close menu" : "Open menu"}
            onClick={() => setMobileOpen((prev) => !prev)}
          >
            {mobileOpen ? (
              <X className="h-4 w-4" aria-hidden="true" />
            ) : (
              <Menu className="h-4 w-4" aria-hidden="true" />
            )}
          </button>
        </div>
      </div>

      {mobileOpen ? (
        <nav
          id={menuId}
          aria-label="Mobile"
          className="border-t border-[var(--border-subtle)] bg-[var(--bg-primary)] px-4 py-3 md:hidden"
        >
          <ul className="flex flex-col gap-1">
            {navItems.map((item) => {
              const isActive =
                pathname === item.href || pathname.startsWith(`${item.href}/`);
              return (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    aria-current={isActive ? "page" : undefined}
                    onClick={() => setMobileOpen(false)}
                    className={cn(
                      "block rounded-[var(--radius-sm)] px-3 py-2 text-sm",
                      isActive
                        ? "bg-[var(--bg-secondary)] font-medium text-[var(--text-primary)] underline decoration-[var(--accent-primary)] decoration-2 underline-offset-4"
                        : "text-[var(--text-muted)] hover:bg-[var(--bg-secondary)]",
                    )}
                  >
                    {item.label}
                  </Link>
                </li>
              );
            })}
            <li>
              <Link
                href="/saved"
                aria-current={pathname === "/saved" ? "page" : undefined}
                onClick={() => setMobileOpen(false)}
                className="block rounded-[var(--radius-sm)] px-3 py-2 text-sm text-[var(--text-muted)] hover:bg-[var(--bg-secondary)]"
              >
                Saved
              </Link>
            </li>
          </ul>
        </nav>
      ) : null}
    </header>
  );
}
