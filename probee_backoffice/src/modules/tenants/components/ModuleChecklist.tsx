"use client";

import { Checkbox } from "@/shared/ui";
import type { ModuleCatalogItem, ModuleKey } from "@/types/platform";

interface ModuleChecklistProps {
  catalog: ModuleCatalogItem[];
  selected: ModuleKey[];
  onChange: (modules: ModuleKey[]) => void;
  disabled?: boolean;
}

export function ModuleChecklist({ catalog, selected, onChange, disabled }: ModuleChecklistProps) {
  function toggle(module: ModuleKey) {
    const next = selected.includes(module)
      ? selected.filter((item) => item !== module)
      : [...selected, module];
    onChange(catalog.map((item) => item.module).filter((item) => next.includes(item)));
  }

  return (
    <fieldset className="grid gap-1 sm:grid-cols-2">
      <legend className="sr-only">Módulos habilitados</legend>
      {catalog.map((item) => (
        <Checkbox
          key={item.module}
          label={item.label}
          description={item.description}
          checked={selected.includes(item.module)}
          disabled={disabled}
          onChange={() => toggle(item.module)}
        />
      ))}
    </fieldset>
  );
}
