import { TenantDetailView } from "@/modules/tenants/components/TenantDetailView";

interface TenantPageProps {
  params: Promise<{ tenantId: string }>;
}

export default async function TenantPage({ params }: TenantPageProps) {
  const { tenantId } = await params;
  return <TenantDetailView tenantId={tenantId} />;
}
