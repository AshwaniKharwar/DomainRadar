import { PUBLIC_BRAND_NAME } from "@/lib/config";

export default function AffiliateDisclosurePage() {
  return (
    <article className="mx-auto max-w-2xl space-y-4">
      <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
        Affiliate Disclosure
      </h1>
      <p className="text-sm text-[var(--text-muted)]">
        {PUBLIC_BRAND_NAME} is free to browse and monetizes primarily through
        registrar affiliate commissions when users choose to register a domain
        after clicking an outbound link.
      </p>
      <p className="text-sm text-[var(--text-muted)]">
        <strong>Ranking Neutrality Guarantee:</strong> Search rankings,
        discovery scores, and &ldquo;Cheapest&rdquo; registrar highlights never
        depend on affiliate commission rates. Even if a registrar pays zero
        commission, it is still ranked and highlighted first whenever it offers
        the lowest price.
      </p>
      <p className="text-sm text-[var(--text-muted)]">
        In demo mode, outbound affiliate tracking links are inactive. Live
        affiliate links will use{" "}
        <code>rel=&quot;sponsored nofollow noopener&quot;</code> and route
        through allowlisted registrar URLs.
      </p>
    </article>
  );
}
