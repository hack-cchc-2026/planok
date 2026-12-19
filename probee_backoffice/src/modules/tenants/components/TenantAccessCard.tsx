import { Card } from "@/shared/ui";
import type { Tenant } from "@/types/platform";

const TENANT_APP_URL = process.env.NEXT_PUBLIC_TENANT_APP_URL ?? "";

export function TenantAccessCard({ tenant }: { tenant: Tenant }) {
  return (
    <Card className="flex flex-col gap-3 p-5">
      <h2 className="text-base font-semibold text-content-strong">Cómo ingresan</h2>
      <ol className="flex list-decimal flex-col gap-1.5 pl-5 text-sm text-content">
        <li>
          {"Abren "}
          {TENANT_APP_URL
            ? <a href={TENANT_APP_URL} target="_blank" rel="noreferrer" className="font-medium text-brand-700 underline">{TENANT_APP_URL}</a>
            : "la app de Probee"}
          .
        </li>
        <li>
          {"Escriben la organización "}
          <code className="rounded bg-canvas px-1.5 py-0.5 font-mono text-xs text-content-strong">{tenant.slug}</code>
          , su correo y su contraseña.
        </li>
        <li>Ven solo los módulos habilitados para los que tienen permiso.</li>
      </ol>
    </Card>
  );
}
