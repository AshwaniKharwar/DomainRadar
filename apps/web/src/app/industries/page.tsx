import { EmptyState } from "@/components/ui/empty-state";

export default function IndustriesPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-[var(--text-primary)]">
          Industries
        </h1>
        <p className="mt-1 text-sm text-[var(--text-muted)]">
          Browse verified available domains grouped by launch industry.
        </p>
      </div>
      <EmptyState
        title="No industry catalogs seeded yet"
        description="Ten launch industries (AI, AI Agents, Developer Tools, SaaS, FinTech, HealthTech, EdTech, Cybersecurity, E-commerce & D2C, AgriTech) will be seeded in Milestone 1."
      />
    </div>
  );
}
