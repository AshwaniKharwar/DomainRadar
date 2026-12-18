import { PUBLIC_BRAND_NAME } from "@/lib/config";

export default function ContactPage() {
  return (
    <article className="mx-auto max-w-2xl space-y-4">
      <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
        Contact
      </h1>
      <p className="text-sm text-[var(--text-muted)]">
        For product feedback, registrar integration inquiries, or privacy
        requests regarding {PUBLIC_BRAND_NAME}, reach out through the repository
        or configured support address prior to public launch.
      </p>
    </article>
  );
}
