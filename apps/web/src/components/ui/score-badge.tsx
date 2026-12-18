interface ScoreBadgeProps {
  score: number | null | undefined;
  label?: string | null;
  showLabel?: boolean;
}

export function ScoreBadge({
  score,
  label,
  showLabel = false,
}: ScoreBadgeProps) {
  if (score === null || score === undefined) {
    return <span className="text-xs text-[var(--text-muted)]">—</span>;
  }

  return (
    <span className="inline-flex items-center gap-1.5 font-mono text-xs">
      <span className="inline-flex min-w-8 items-center justify-center rounded-[var(--radius-sm)] border border-[var(--border-subtle)] bg-[var(--bg-secondary)] px-1.5 py-0.5 font-semibold text-[var(--text-primary)]">
        {score}
      </span>
      {showLabel && label ? (
        <span className="font-sans text-[var(--text-muted)]">{label}</span>
      ) : null}
    </span>
  );
}
