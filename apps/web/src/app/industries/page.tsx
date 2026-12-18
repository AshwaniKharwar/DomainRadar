import { IndustryListView } from "@/features/industries/IndustryListView";
import { fetchIndustries } from "@/lib/api/server";

export default async function IndustriesPage() {
  const industries = await fetchIndustries();
  return <IndustryListView industries={industries} />;
}
