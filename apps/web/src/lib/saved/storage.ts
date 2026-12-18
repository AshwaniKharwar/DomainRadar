"use client";

import { useCallback, useEffect, useState } from "react";

export interface SavedDomainEntry {
  name: string;
  tld: string;
  score_total: number | null;
  best_reg_price_usd: number | null;
  best_renew_price_usd: number | null;
  best_three_year_cost_usd: number | null;
  cheapest_registrar_name: string | null;
  industries: string[];
  availability_status: string;
  saved_at: string;
}

const STORAGE_KEY = "domainradar:saved:v1";
const SYNC_EVENT = "domainradar:saved-updated";

export function readSavedDomains(): SavedDomainEntry[] {
  if (typeof window === "undefined") {
    return [];
  }
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) {
      return [];
    }
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? (parsed as SavedDomainEntry[]) : [];
  } catch {
    return [];
  }
}

export function writeSavedDomains(entries: SavedDomainEntry[]): void {
  if (typeof window === "undefined") {
    return;
  }
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(entries));
  window.dispatchEvent(new CustomEvent(SYNC_EVENT));
}

export function toggleSavedDomain(entry: SavedDomainEntry): boolean {
  const existing = readSavedDomains();
  const found = existing.some((item) => item.name === entry.name);
  const next = found
    ? existing.filter((item) => item.name !== entry.name)
    : [entry, ...existing];
  writeSavedDomains(next);
  return !found;
}

export function removeSavedDomain(name: string): void {
  const existing = readSavedDomains();
  writeSavedDomains(existing.filter((item) => item.name !== name));
}

export function buildSavedCsv(entries: SavedDomainEntry[]): string {
  const header = [
    "domain",
    "extension",
    "status",
    "ai_score",
    "reg_price_usd",
    "renew_price_usd",
    "three_year_cost_usd",
    "cheapest_registrar",
    "industries",
    "saved_at",
  ];
  const escape = (val: string) => `"${val.replaceAll('"', '""')}"`;
  const rows = entries.map((e) =>
    [
      e.name,
      e.tld,
      e.availability_status,
      e.score_total !== null ? String(e.score_total) : "",
      e.best_reg_price_usd !== null ? e.best_reg_price_usd.toFixed(2) : "",
      e.best_renew_price_usd !== null ? e.best_renew_price_usd.toFixed(2) : "",
      e.best_three_year_cost_usd !== null
        ? e.best_three_year_cost_usd.toFixed(2)
        : "",
      e.cheapest_registrar_name ?? "",
      e.industries.join("; "),
      e.saved_at,
    ]
      .map(escape)
      .join(","),
  );
  return [header.join(","), ...rows].join("\n");
}

export function useSavedDomains() {
  const [items, setItems] = useState<SavedDomainEntry[]>([]);

  const refresh = useCallback(() => {
    setItems(readSavedDomains());
  }, []);

  useEffect(() => {
    refresh();
    const onSync = () => refresh();
    window.addEventListener(SYNC_EVENT, onSync);
    window.addEventListener("storage", onSync);
    return () => {
      window.removeEventListener(SYNC_EVENT, onSync);
      window.removeEventListener("storage", onSync);
    };
  }, [refresh]);

  const isSaved = useCallback(
    (name: string) => items.some((i) => i.name === name),
    [items],
  );

  const toggle = useCallback((entry: SavedDomainEntry) => {
    return toggleSavedDomain(entry);
  }, []);

  const remove = useCallback((name: string) => {
    removeSavedDomain(name);
  }, []);

  return { items, isSaved, toggle, remove };
}
