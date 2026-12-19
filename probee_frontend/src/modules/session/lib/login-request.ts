import { requestJson } from "@/shared/lib/api";
import type { Session, SessionUser } from "@/types";
import { normalizeTenantSlug, type LoginFormValues } from "./validate-login-form";

interface LoginResponse {
  accessToken: string;
  expiresIn: number;
  user: SessionUser;
}

const DEMO_SESSION_HOURS = 8;

const MEMORY_USER: SessionUser = {
  id: "memory-user",
  name: "Persona de ejemplo",
  email: "ejemplo@demo.probee.cl",
  tenant: { id: "memory", slug: "demo", name: "Auditorio de demostración" },
  enabledModules: ["plan", "evidence", "review", "dashboard", "report"],
  permissions: {
    plan: ["read"],
    evidence: ["read", "write"],
    review: ["read", "approve"],
    dashboard: ["read"],
    report: ["read"],
  },
};

export async function loginRequest(
  values: LoginFormValues,
  isMemoryMode: boolean,
  now: number = Date.now(),
): Promise<Session> {
  if (isMemoryMode) {
    return {
      accessToken: "memory",
      expiresAt: now + DEMO_SESSION_HOURS * 3_600_000,
      user: { ...MEMORY_USER, email: values.email.trim().toLowerCase() },
    };
  }

  const response = await requestJson<LoginResponse>("/api/auth/login", {
    method: "POST",
    body: {
      tenantSlug: normalizeTenantSlug(values.tenantSlug),
      email: values.email.trim(),
      password: values.password,
    },
  });

  return {
    accessToken: response.accessToken,
    expiresAt: now + response.expiresIn * 1_000,
    user: response.user,
  };
}
