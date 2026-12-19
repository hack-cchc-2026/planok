export interface LoginFormValues {
  tenantSlug: string;
  email: string;
  password: string;
}

export type LoginFormErrors = Partial<Record<keyof LoginFormValues, string>>;

const SLUG_PATTERN = /^[a-z0-9](?:[a-z0-9-]{0,38}[a-z0-9])?$/;
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function normalizeTenantSlug(rawSlug: string): string {
  return rawSlug.trim().toLowerCase();
}

export function validateLoginForm(values: LoginFormValues): LoginFormErrors {
  const errors: LoginFormErrors = {};
  const slug = normalizeTenantSlug(values.tenantSlug);

  if (!slug)
    errors.tenantSlug = "Escribe el identificador de tu organización.";
  else if (!SLUG_PATTERN.test(slug))
    errors.tenantSlug = "Usa solo letras minúsculas, números y guiones.";

  if (!values.email.trim())
    errors.email = "Escribe tu correo.";
  else if (!EMAIL_PATTERN.test(values.email.trim()))
    errors.email = "Revisa el formato del correo.";

  if (!values.password)
    errors.password = "Escribe tu contraseña.";

  return errors;
}
