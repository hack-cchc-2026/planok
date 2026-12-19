import { Camera, ShieldCheck, UserCheck, type LucideIcon } from "lucide-react";

import { BrandMark } from "@/shared/ui";

interface Highlight {
  icon: LucideIcon;
  title: string;
  description: string;
}

const HIGHLIGHTS: Highlight[] = [
  {
    icon: Camera,
    title: "Evidencia con contexto",
    description: "Cada foto guarda la hora, la ubicación y quién la tomó.",
  },
  {
    icon: ShieldCheck,
    title: "Reglas fijas",
    description: "Detectamos fotos repetidas, antiguas o fuera de zona sin inteligencia artificial.",
  },
  {
    icon: UserCheck,
    title: "Una persona decide",
    description: "Cada evidencia dudosa la confirma o la rechaza el revisor.",
  },
];

export function BrandPanel() {
  return (
    <section className="dark relative hidden flex-col justify-between overflow-hidden bg-space-canvas p-12 text-content lg:flex">
      <svg
        aria-hidden
        className="pointer-events-none absolute inset-0 h-full w-full opacity-[0.16]"
        xmlns="http://www.w3.org/2000/svg"
      >
        <defs>
          <pattern id="brand-grid" width="48" height="48" patternUnits="userSpaceOnUse">
            <path d="M48 0H0V48" fill="none" stroke="#608efa" strokeWidth="1" />
          </pattern>
        </defs>
        <rect width="100%" height="100%" fill="url(#brand-grid)" />
      </svg>

      <svg
        aria-hidden
        viewBox="0 0 400 300"
        className="pointer-events-none absolute -bottom-6 -right-10 h-[230px] w-[320px] opacity-25"
        fill="none"
        stroke="#9fb0d6"
        strokeWidth="2"
      >
        <rect x="20" y="20" width="360" height="260" rx="4" />
        <path d="M110 20V90H290V20M20 120H380M150 120V280M250 120V280" />
        <path d="M60 150h60M60 170h60M60 190h60M280 150h60M280 170h60M280 190h60" strokeDasharray="4 6" />
        <path d="M170 280v-40a30 30 0 0 1 60 0v40" />
      </svg>

      <BrandMark className="relative [&_span]:text-frost-50" />

      <div className="relative flex max-w-lg flex-col gap-10">
        <div className="flex flex-col gap-4">
          <h2 className="text-4xl font-semibold leading-[1.1] tracking-tight text-frost-50 [text-wrap:balance]">
            El avance de tu obra, demostrado con evidencia.
          </h2>
          <p className="text-lg text-frost-200">
            Compara lo planificado con lo construido y decide con fotos verificadas.
          </p>
        </div>

        <ul className="flex flex-col gap-5">
          {HIGHLIGHTS.map((highlight) => (
            <li key={highlight.title} className="flex items-start gap-4">
              <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-white/[0.07] text-brand-300 ring-1 ring-inset ring-white/10">
                <highlight.icon className="h-5 w-5" aria-hidden />
              </span>

              <div className="flex flex-col gap-0.5">
                <p className="text-base font-semibold text-frost-50">{highlight.title}</p>
                <p className="text-sm text-frost-300">{highlight.description}</p>
              </div>
            </li>
          ))}
        </ul>
      </div>

      <p className="relative text-sm text-frost-400">Hack CChC 2026 · Caso auditorio</p>
    </section>
  );
}
