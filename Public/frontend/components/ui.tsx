import type {
  ButtonHTMLAttributes,
  InputHTMLAttributes,
  ReactNode,
} from "react";

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary";
};

export function Button({
  variant = "primary",
  className = "",
  ...props
}: ButtonProps) {
  const styles =
    variant === "primary"
      ? "btn-primary"
      : "border border-line bg-white text-navy-900 hover:bg-blue-soft";

  return (
    <button
      className={`rounded-lg px-4 py-2 font-semibold transition-colors ${styles} ${className}`}
      {...props}
    />
  );
}

export function TextField({
  label,
  id,
  className = "",
  ...props
}: InputHTMLAttributes<HTMLInputElement> & { label: string; id: string }) {
  return (
    <label className="grid gap-2 text-sm font-medium text-ink" htmlFor={id}>
      {label}
      <input
        id={id}
        className={`min-h-11 rounded-lg border border-line bg-white px-3 text-base ${className}`}
        {...props}
      />
    </label>
  );
}

export function Checkbox({
  label,
  id,
  ...props
}: Omit<InputHTMLAttributes<HTMLInputElement>, "type"> & {
  label: string;
  id: string;
}) {
  return (
    <label className="flex items-start gap-3 text-sm text-ink" htmlFor={id}>
      <input className="mt-1 size-4 accent-orange" id={id} type="checkbox" {...props} />
      <span>{label}</span>
    </label>
  );
}

export function Card({ children }: { children: ReactNode }) {
  return (
    <section className="rounded-card border border-line bg-white p-6 shadow-card">
      {children}
    </section>
  );
}

export function Badge({ children }: { children: ReactNode }) {
  return (
    <span className="inline-flex rounded-full bg-blue-soft px-3 py-1 text-sm font-medium text-navy-800">
      {children}
    </span>
  );
}

export function FilterChip({
  children,
  selected = false,
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & {
  children: ReactNode;
  selected?: boolean;
}) {
  return (
    <button
      aria-pressed={selected}
      className={`rounded-full border px-3 py-1 text-sm ${
        selected
          ? "border-navy-800 bg-navy-800 text-white"
          : "border-line bg-white text-ink"
      }`}
      type="button"
      {...props}
    >
      {children}
    </button>
  );
}

export type PaginationLabels = {
  nav: string;
  previous: string;
  next: string;
  status: (page: number, total: number) => string;
};

export function Pagination({
  page,
  pageCount,
  onPageChange,
  labels,
}: {
  page: number;
  pageCount: number;
  onPageChange: (page: number) => void;
  labels: PaginationLabels;
}) {
  return (
    <nav aria-label={labels.nav} className="flex items-center gap-3">
      <Button
        disabled={page <= 1}
        onClick={() => onPageChange(page - 1)}
        type="button"
        variant="secondary"
      >
        {labels.previous}
      </Button>
      <span aria-live="polite">{labels.status(page, pageCount)}</span>
      <Button
        disabled={page >= pageCount}
        onClick={() => onPageChange(page + 1)}
        type="button"
        variant="secondary"
      >
        {labels.next}
      </Button>
    </nav>
  );
}

export function Toast({ children }: { children: ReactNode }) {
  return (
    <div
      aria-live="polite"
      className="rounded-lg border border-line bg-white p-4 shadow-card"
      role="status"
    >
      {children}
    </div>
  );
}
