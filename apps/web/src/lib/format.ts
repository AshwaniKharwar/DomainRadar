export function formatUsd(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "—";
  }
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(value);
}

export function formatUtcTimestamp(iso: string | null | undefined): string {
  if (!iso) {
    return "Unverified";
  }
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) {
    return "Unverified";
  }
  return `${date.toISOString().slice(0, 16).replace("T", " ")} UTC`;
}
