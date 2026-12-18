import { PUBLIC_BRAND_NAME } from "@/lib/config";

export default function AboutPage() {
  return (
    <article className="mx-auto max-w-2xl space-y-4">
      <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
        About {PUBLIC_BRAND_NAME}
      </h1>
      <p className="text-sm text-[var(--text-muted)]">
        {PUBLIC_BRAND_NAME} helps founders, developers, and teams discover
        available domain names and compare registrar registration, renewal, and
        three-year costs transparently.
      </p>
      <p className="text-sm text-[var(--text-muted)]">
        Every displayed availability status and price includes its data source
        and verification timestamp. In demo mode, sample data is explicitly
        labeled &ldquo;Demo data&rdquo; throughout the interface.
      </p>
    </article>
  );
}
