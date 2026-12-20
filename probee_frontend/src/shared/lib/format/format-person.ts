/** Nombre de la persona con su empresa, si se sabe: «Carlos Soto (Constructora Andes)». */
export function formatPerson(name: string, company?: string | null): string {
  return company ? `${name} (${company})` : name;
}
