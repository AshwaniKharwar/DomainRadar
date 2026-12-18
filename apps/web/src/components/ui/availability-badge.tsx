import { Badge } from "@/components/ui/badge";

interface AvailabilityBadgeProps {
  status: string;
}

const LABELS: Record<string, string> = {
  available: "Available",
  taken: "Taken",
  premium: "Premium",
  unknown: "Unknown",
  unverified: "Unverified",
};

export function AvailabilityBadge({ status }: AvailabilityBadgeProps) {
  const normalized = status.toLowerCase();
  const label = LABELS[normalized] ?? "Unverified";

  if (normalized === "available") {
    return <Badge variant="available">{label}</Badge>;
  }

  return <Badge variant="neutral">{label}</Badge>;
}
