import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeAll, describe, expect, it, vi } from "vitest";

import type { ProjectSummary } from "@/types";

import { ProjectFormModal } from "./ProjectFormModal";

const PROJECT: ProjectSummary = {
  id: "n1",
  name: "Teatro Norte",
  status: "borrador",
  cutoffDate: null,
  address: "Av. Matta 123",
  startDate: "2027-01-05",
  endDate: null,
};

function renderModal(project: ProjectSummary | null = null, onSubmit = vi.fn().mockResolvedValue(undefined)) {
  const onClose = vi.fn();
  render(<ProjectFormModal isOpen project={project} onClose={onClose} onSubmit={onSubmit} />);

  return { onSubmit, onClose };
}

describe("ProjectFormModal", () => {
  beforeAll(() => {
    // jsdom no trae matchMedia; la modal la usa para el modo móvil.
    vi.stubGlobal("matchMedia", (query: string) => ({
      matches: false,
      media: query,
      addEventListener: () => {},
      removeEventListener: () => {},
    }));
  });

  it("creates a project with its name, address and dates", async () => {
    const { onSubmit, onClose } = renderModal();

    expect(screen.getByRole("dialog", { name: "Nuevo proyecto" })).toBeTruthy();
    expect(screen.queryByLabelText(/Fecha de corte/)).toBeNull();
    fireEvent.change(screen.getByLabelText("Nombre del proyecto"), { target: { value: "Teatro Norte" } });
    fireEvent.change(screen.getByLabelText(/Dirección/), { target: { value: "Av. Matta 123" } });
    fireEvent.change(screen.getByLabelText(/Fecha de inicio/), { target: { value: "2027-01-05" } });
    fireEvent.click(screen.getByRole("button", { name: "Crear proyecto" }));

    await waitFor(() => expect(onClose).toHaveBeenCalled());
    expect(onSubmit).toHaveBeenCalledWith({
      name: "Teatro Norte",
      address: "Av. Matta 123",
      startDate: "2027-01-05",
      endDate: "",
      cutoffDate: "",
    });
  });

  it("asks for the name before creating", () => {
    renderModal();

    expect((screen.getByRole("button", { name: "Crear proyecto" }) as HTMLButtonElement).disabled).toBe(true);
  });

  it("does not accept an end date before the start", () => {
    const { onSubmit } = renderModal();

    fireEvent.change(screen.getByLabelText("Nombre del proyecto"), { target: { value: "Bodega" } });
    fireEvent.change(screen.getByLabelText(/Fecha de inicio/), { target: { value: "2027-03-01" } });
    fireEvent.change(screen.getByLabelText(/Fecha de término/), { target: { value: "2027-02-01" } });

    expect(screen.getByText("La fecha de término no puede ser anterior a la de inicio.")).toBeTruthy();
    expect((screen.getByRole("button", { name: "Crear proyecto" }) as HTMLButtonElement).disabled).toBe(true);
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it("edits an existing project starting from its data", () => {
    renderModal(PROJECT);

    expect(screen.getByRole("dialog", { name: "Editar proyecto" })).toBeTruthy();
    expect((screen.getByLabelText("Nombre del proyecto") as HTMLInputElement).value).toBe("Teatro Norte");
    expect((screen.getByLabelText(/Dirección/) as HTMLInputElement).value).toBe("Av. Matta 123");
    expect(screen.getByLabelText(/Fecha de corte/)).toBeTruthy();
    expect(screen.getByRole("button", { name: "Guardar cambios" })).toBeTruthy();
  });

  it("shows the server error and stays open", async () => {
    const { onClose } = renderModal(null, vi.fn().mockRejectedValue(new Error("Sin conexión")));

    fireEvent.change(screen.getByLabelText("Nombre del proyecto"), { target: { value: "Bodega" } });
    fireEvent.click(screen.getByRole("button", { name: "Crear proyecto" }));

    expect((await screen.findByRole("alert")).textContent).toBe("Sin conexión");
    expect(onClose).not.toHaveBeenCalled();
  });
});
