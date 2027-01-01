// @vitest-environment jsdom
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { DirectoryClaimForm } from "./directory-claim-form";

const labels = {
  evidence: "Lien de preuve",
  message: "Informations complémentaires",
  submit: "Envoyer la demande",
  working: "Envoi en cours",
  submitted: "Demande envoyée.",
  duplicate: "Demande déjà en attente.",
  closed: "Demandes désactivées.",
  signInRequired: "Connexion requise.",
  unavailable: "Service indisponible.",
  invalid: "Demande invalide.",
};

afterEach(() => vi.unstubAllGlobals());

describe("DirectoryClaimForm", () => {
  it("shows the backend closed state without reporting a false success", async () => {
    const fetchMock = vi.fn<typeof fetch>()
      .mockResolvedValueOnce(Response.json({ csrfToken: "csrf" }))
      .mockResolvedValueOnce(Response.json({ detail: "closed" }, { status: 503 }));
    vi.stubGlobal("fetch", fetchMock);
    render(<DirectoryClaimForm labels={labels} organization="example-org" />);
    fireEvent.change(screen.getByLabelText("Lien de preuve"), {
      target: { value: "https://example.test/proof" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Envoyer la demande" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Demandes désactivées.");
    expect(screen.queryByRole("status")).toBeNull();
    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(2));
  });

  it("announces a claim only after a successful 201 response", async () => {
    const fetchMock = vi.fn<typeof fetch>()
      .mockResolvedValueOnce(Response.json({ csrfToken: "csrf" }))
      .mockResolvedValueOnce(Response.json({ id: 1 }, { status: 201 }));
    vi.stubGlobal("fetch", fetchMock);
    render(<DirectoryClaimForm labels={labels} organization="example-org" />);
    fireEvent.change(screen.getByLabelText("Lien de preuve"), {
      target: { value: "https://example.test/proof" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Envoyer la demande" }));

    expect(await screen.findByRole("status")).toHaveTextContent("Demande envoyée.");
    expect(fetchMock.mock.calls[1]?.[1]).toEqual(
      expect.objectContaining({
        method: "POST",
        headers: expect.objectContaining({ "X-CSRFToken": "csrf" }),
      }),
    );
  });
});
