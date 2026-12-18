export default function DiscoverLoading() {
  return (
    <div role="status" aria-busy="true" className="space-y-6">
      <span className="visually-hidden">Loading domains...</span>
      <div className="h-8 w-56 animate-pulse rounded-[var(--radius-sm)] bg-[var(--bg-secondary)]" />
      <div className="h-28 w-full animate-pulse rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)]" />
      <div className="h-96 w-full animate-pulse rounded-[var(--radius-md)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)]" />
    </div>
  );
}
