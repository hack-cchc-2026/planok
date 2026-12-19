import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeAll, describe, expect, it, vi } from "vitest";

import { CreateProjectModal } from "./CreateProjectModal";

const CREATED = { id: "n1", name: "Teatro Norte", status: "activo" as const, cutoffDate: null };

function renderModal(canActivate: boolean, onCreate = vi.fn().mockResolvedValue(CREATED)) {
  const onClose = vi.fn();
  render(<CreateProjectModal isOpen canActivate={canActivate} onClose={onClose} onCreate={onCreate} />);

  return { onCreate, onClose };
}

describe("CreateProjectModal", () => {
  beforeAll(() => {
    // jsdom no trae matchMedia; la modal la usa para el modo móvil.
    vi.stubGlobal("matchMedia", (query: string) => ({
      matches: false,
      media: query,
      addEventListener: () => {},
      removeEventListener: () => {},
    }));
  });

  it("creates the project with the trimmed name and activates it by default", async () => {
    const { onCreate, onClose } = renderModal(true);

    fireEvent.change(screen.getByLabelText("Nombre del proyecto"), { target: { value: "  Teatro Norte " } });
    fireEvent.click(screen.getByRole("button", { name: "Crear proyecto" }));

    await waitFor(() => expect(onClose).toHaveBeenCalled());
    expect(onCreate).toHaveBeenCalledWith({ name: "Teatro Norte", activate: true });
  });

  it("leaves the project in draft for someone who cannot approve the plan", async () => {
    const { onCreate } = renderModal(false);

    expect(screen.queryByRole("checkbox")).toBeNull();
    fireEvent.change(screen.getByLabelText("Nombre del proyecto"), { target: { value: "Bodega" } });
    fireEvent.click(screen.getByRole("button", { name: "Crear proyecto" }));

    await waitFor(() => expect(onCreate).toHaveBeenCalledWith({ name: "Bodega", activate: false }));
  });

  it("does not allow an empty name and shows the server error", async () => {
    const { onClose } = renderModal(true, vi.fn().mockRejectedValue(new Error("Ya existe")));

    expect(screen.getByRole("button", { name: "Crear proyecto" })).toBeDisabled();
    fireEvent.change(screen.getByLabelText("Nombre del proyecto"), { target: { value: "Teatro" } });
    fireEvent.click(screen.getByRole("button", { name: "Crear proyecto" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Ya existe");
    expect(onClose).not.toHaveBeenCalled();
  });
});
