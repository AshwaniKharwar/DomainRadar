import Link from "next/link";

interface SiteFooterProps {
  appName: string;
}

export function SiteFooter({ appName }: SiteFooterProps) {
  return (
    <footer className="border-t border-[var(--border-subtle)] bg-[var(--bg-secondary)]">
      <div className="mx-auto flex max-w-[var(--max-content-width)] flex-col gap-3 px-4 py-6 text-xs text-[var(--text-muted)] sm:flex-row sm:items-center sm:justify-between sm:px-6">
        <p>
          {appName} — Transparent domain discovery and registrar price
          comparison. Rankings are independent of affiliate commissions.
        </p>
        <div className="flex flex-wrap items-center gap-4">
          <Link href="/discover" className="hover:text-[var(--text-primary)]">
            Discover
          </Link>
          <Link href="/industries" className="hover:text-[var(--text-primary)]">
            Industries
          </Link>
          <Link href="/compare" className="hover:text-[var(--text-primary)]">
            Price Comparison
          </Link>
        </div>
      </div>
    </footer>
  );
}
