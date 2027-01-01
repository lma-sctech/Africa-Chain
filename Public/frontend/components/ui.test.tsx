// @vitest-environment jsdom
import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { Badge, Button, Card, Checkbox, FilterChip, Pagination, TextField, Toast } from "./ui";

const labels = {
  nav: "Pagination",
  previous: "Précédent",
  next: "Suivant",
  status: (page: number, total: number) => `Page ${page} sur ${total}`,
};

describe("Button", () => {
  it("applique la variante principale de la charte par défaut", () => {
    render(<Button>Envoyer</Button>);
    expect(screen.getByRole("button", { name: "Envoyer" })).toHaveClass("btn-primary");
  });

  it("applique la variante secondaire et transmet le type", () => {
    render(
      <Button type="submit" variant="secondary">
        Valider
      </Button>,
    );
    const button = screen.getByRole("button", { name: "Valider" });
    expect(button).not.toHaveClass("btn-primary");
    expect(button).toHaveAttribute("type", "submit");
  });
});

describe("TextField", () => {
  it("associe le libellé au champ", () => {
    render(<TextField id="email" label="Adresse e-mail" />);
    expect(screen.getByLabelText("Adresse e-mail")).toHaveAttribute("id", "email");
  });
});

describe("Checkbox", () => {
  it("associe le libellé à la case à cocher", () => {
    render(<Checkbox id="cgu" label="J’accepte" />);
    expect(screen.getByLabelText("J’accepte")).toHaveAttribute("type", "checkbox");
  });
});

describe("Card", () => {
  it("affiche son contenu", () => {
    render(<Card>Contenu de carte</Card>);
    expect(screen.getByText("Contenu de carte")).toBeInTheDocument();
  });
});

describe("Badge", () => {
  it("affiche son contenu", () => {
    render(<Badge>Nouveau</Badge>);
    expect(screen.getByText("Nouveau")).toBeInTheDocument();
  });
});

describe("FilterChip", () => {
  it("expose son état avec aria-pressed", () => {
    const { rerender } = render(<FilterChip>Maritime</FilterChip>);
    expect(screen.getByRole("button", { name: "Maritime" })).toHaveAttribute(
      "aria-pressed",
      "false",
    );
    rerender(<FilterChip selected>Maritime</FilterChip>);
    expect(screen.getByRole("button", { name: "Maritime" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
  });
});

describe("Pagination", () => {
  it("désactive le bouton précédent sur la première page", () => {
    render(<Pagination labels={labels} onPageChange={() => {}} page={1} pageCount={3} />);
    expect(screen.getByRole("button", { name: "Précédent" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Suivant" })).toBeEnabled();
  });

  it("désactive le bouton suivant sur la dernière page", () => {
    render(<Pagination labels={labels} onPageChange={() => {}} page={3} pageCount={3} />);
    expect(screen.getByRole("button", { name: "Suivant" })).toBeDisabled();
  });

  it("demande la page voisine et affiche les libellés reçus", () => {
    const onPageChange = vi.fn();
    render(<Pagination labels={labels} onPageChange={onPageChange} page={2} pageCount={3} />);

    fireEvent.click(screen.getByRole("button", { name: "Précédent" }));
    fireEvent.click(screen.getByRole("button", { name: "Suivant" }));

    expect(onPageChange).toHaveBeenNthCalledWith(1, 1);
    expect(onPageChange).toHaveBeenNthCalledWith(2, 3);
    expect(screen.getByRole("navigation", { name: "Pagination" })).toBeInTheDocument();
    expect(screen.getByText("Page 2 sur 3")).toBeInTheDocument();
  });
});

describe("Toast", () => {
  it("s’annonce comme un statut", () => {
    render(<Toast>Enregistré</Toast>);
    expect(screen.getByRole("status")).toHaveTextContent("Enregistré");
  });
});
