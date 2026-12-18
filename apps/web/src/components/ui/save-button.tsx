"use client";

import { Bookmark } from "lucide-react";
import { cn } from "@/lib/utils";
import { type SavedDomainEntry, useSavedDomains } from "@/lib/saved/storage";

interface SaveButtonProps {
  entry: Omit<SavedDomainEntry, "saved_at">;
  showLabel?: boolean;
  className?: string;
}

export function SaveButton({
  entry,
  showLabel = false,
  className,
}: SaveButtonProps) {
  const { isSaved, toggle } = useSavedDomains();
  const saved = isSaved(entry.name);

  function handleClick() {
    toggle({
      ...entry,
      saved_at: new Date().toISOString(),
    });
  }

  return (
    <button
      type="button"
      onClick={handleClick}
      aria-pressed={saved}
      aria-label={
        saved ? `Remove ${entry.name} from saved` : `Save ${entry.name}`
      }
      title={saved ? "Saved" : "Save domain"}
      className={cn(
        "inline-flex min-h-7 min-w-7 items-center justify-center gap-1 rounded-[var(--radius-sm)] border px-2 text-xs font-medium transition-colors",
        saved
          ? "border-[var(--accent-primary)] bg-[var(--accent-primary)]/5 text-[var(--accent-primary)]"
          : "border-[var(--border-subtle)] bg-[var(--bg-primary)] text-[var(--text-muted)] hover:bg-[var(--bg-secondary)] hover:text-[var(--text-primary)]",
        className,
      )}
    >
      <Bookmark
        className={cn("h-3.5 w-3.5", saved && "fill-current")}
        aria-hidden="true"
      />
      {showLabel ? <span>{saved ? "Saved" : "Save"}</span> : null}
    </button>
  );
}
