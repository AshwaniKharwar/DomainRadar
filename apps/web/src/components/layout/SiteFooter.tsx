import Link from "next/link";

interface SiteFooterProps {
  appName: string;
}

export function SiteFooter({ appName }: SiteFooterProps) {
  return (
    <footer className="border-t border-[var(--border-subtle)] bg-[var(--bg-secondary)]">
      <div className="mx-auto flex max-w-[var(--max-content-width)] flex-col gap-4 px-4 py-6 text-xs text-[var(--text-muted)] sm:px-6">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <p>
            {appName} — Transparent domain discovery and registrar price
            comparison. Rankings are independent of affiliate commissions.
          </p>
          <div className="flex flex-wrap items-center gap-4">
            <Link href="/discover" className="hover:text-[var(--text-primary)]">
              Discover
            </Link>
            <Link
              href="/industries"
              className="hover:text-[var(--text-primary)]"
            >
              Industries
            </Link>
            <Link href="/compare" className="hover:text-[var(--text-primary)]">
              Price Comparison
            </Link>
            <Link href="/saved" className="hover:text-[var(--text-primary)]">
              Saved
            </Link>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-x-4 gap-y-2 border-t border-[var(--border-subtle)] pt-3">
          <Link href="/about" className="hover:text-[var(--text-primary)]">
            About
          </Link>
          <Link
            href="/how-scoring-works"
            className="hover:text-[var(--text-primary)]"
          >
            How Scoring Works
          </Link>
          <Link
            href="/how-pricing-works"
            className="hover:text-[var(--text-primary)]"
          >
            How Pricing Works
          </Link>
          <Link
            href="/affiliate-disclosure"
            className="hover:text-[var(--text-primary)]"
          >
            Affiliate Disclosure
          </Link>
          <Link href="/faq" className="hover:text-[var(--text-primary)]">
            FAQ
          </Link>
          <Link href="/privacy" className="hover:text-[var(--text-primary)]">
            Privacy Policy
          </Link>
          <Link href="/terms" className="hover:text-[var(--text-primary)]">
            Terms
          </Link>
          <Link href="/contact" className="hover:text-[var(--text-primary)]">
            Contact
          </Link>
        </div>
      </div>
    </footer>
  );
}
