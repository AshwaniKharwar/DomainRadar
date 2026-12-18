import { EmptyState } from "@/components/ui/empty-state";

export default function GeneratePage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
          AI Domain Generator
        </h1>
        <p className="mt-1 text-sm text-[var(--text-muted)]">
          Generate brandable domain ideas checked for availability before
          display.
        </p>
      </div>
      <EmptyState
        title="AI generator unlocks in Milestone 3"
        description="Gemini-backed domain generation with availability pre-checks, Turnstile, quotas, and monthly budget controls will be enabled in Milestone 3."
      />
    </div>
  );
}
