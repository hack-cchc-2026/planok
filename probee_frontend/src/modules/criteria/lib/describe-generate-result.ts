import type { GenerateCriteriaResult } from "@/types";

function plural(count: number, singular: string, pluralForm: string): string {
  return `${count} ${count === 1 ? singular : pluralForm}`;
}

/** "Se propusieron 30 criterios: 26 con reglas y 4 con el modelo. 2 ya estaban." */
export function describeGenerateResult(result: GenerateCriteriaResult): string {
  const repeated = result.repeated > 0
    ? ` ${plural(result.repeated, "ya estaba propuesto o en la partida", "ya estaban propuestos o en la partida")}.`
    : "";

  if (result.created === 0)
    return `No hay criterios nuevos para proponer.${repeated}`;

  const methods = result.byModel > 0
    ? `${result.byRules} con reglas y ${result.byModel} con el modelo`
    : "todos con reglas";

  return `Se ${result.created === 1 ? "propuso" : "propusieron"} ${plural(result.created, "criterio", "criterios")}: ${methods}.${repeated}`;
}
