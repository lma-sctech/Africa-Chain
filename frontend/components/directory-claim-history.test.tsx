// @vitest-environment jsdom
import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { DirectoryClaimHistory } from "./directory-claim-history";

const labels = {
  historyTitle: "Mes demandes",
  historyLoading: "Chargement",
  historyError: "Historique indisponible",
  historyEmpty: "Aucune demande",
  historyStatus: "Statut",
  historySubmitted: "Envoyée le",
  historyDecision: "Décision le",
  historyPagination: "Pagination",
  historyPrevious: "Précédent",
  historyNext: "Suivant",
  historyPage: "Page",
  pending: "En attente",
  approved: "Approuvée",
  rejected: "Refusée",
};

afterEach(() => vi.unstubAllGlobals());

describe("DirectoryClaimHistory", () => {
  it("renders the current member’s claim status without internal review notes", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        count: 1,
        next: null,
        previous: null,
        results: [
          {
            id: 1,
            organization_slug: "organisation-a",
            organization_name: "Organisation A",
            status: "pending",
            created_at: "2026-12-01T10:00:00Z",
            decided_at: null,
          },
        ],
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<DirectoryClaimHistory labels={labels} locale="fr" />);

    expect(await screen.findByText("Organisation A")).toBeInTheDocument();
    expect(screen.getByText("En attente")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      "/api/directory/claims/?page=1",
      expect.objectContaining({ cache: "no-store" }),
    );
    expect(screen.queryByText(/note interne/i)).not.toBeInTheDocument();
  });
});
