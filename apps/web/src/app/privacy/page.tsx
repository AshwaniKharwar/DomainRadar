import { PUBLIC_BRAND_NAME } from "@/lib/config";

export default function PrivacyPage() {
  return (
    <article className="mx-auto max-w-2xl space-y-4">
      <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
        Privacy Policy
      </h1>
      <p className="text-xs text-[var(--text-muted)]">
        Draft policy reflecting current Milestone 1 behavior — requires human /
        legal review prior to production launch.
      </p>
      <h2 className="text-base font-semibold text-[var(--text-primary)]">
        Data Stored Locally
      </h2>
      <p className="text-sm text-[var(--text-muted)]">
        Saved domains on {PUBLIC_BRAND_NAME} are stored in your browser&apos;s{" "}
        <code>localStorage</code> under <code>domainradar:saved:v1</code> until
        optional account sync is introduced in Milestone 4.
      </p>
      <h2 className="text-base font-semibold text-[var(--text-primary)]">
        Server Logs &amp; Analytics
      </h2>
      <p className="text-sm text-[var(--text-muted)]">
        API requests record correlation IDs, paths, and response status codes
        for operational diagnostics without logging secrets or tokens.
        Third-party product analytics are disabled in Milestone 1 and will be
        gated behind explicit user consent when introduced.
      </p>
    </article>
  );
}
