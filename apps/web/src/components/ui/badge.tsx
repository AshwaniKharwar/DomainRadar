import * as React from "react";
import { cn } from "@/lib/utils";

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "neutral" | "accent" | "available";
}

export function Badge({
  className,
  variant = "neutral",
  ...props
}: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-[var(--radius-sm)] border px-2 py-0.5 text-xs font-medium",
        variant === "neutral" &&
          "border-[var(--border-subtle)] bg-[var(--bg-secondary)] text-[var(--text-muted)]",
        variant === "accent" &&
          "border-[var(--accent-primary)]/20 bg-[var(--accent-primary)]/5 text-[var(--accent-primary)]",
        variant === "available" &&
          "border-[var(--status-available-border)] bg-[var(--status-available-bg)] text-[var(--status-available)]",
        className,
      )}
      {...props}
    />
  );
}
