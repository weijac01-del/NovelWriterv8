import { useState, type ReactNode } from 'react';

interface DetailsDisclosureProps {
  title: string;
  defaultOpen?: boolean;
  children: ReactNode;
}

export function DetailsDisclosure({ title, defaultOpen = false, children }: DetailsDisclosureProps) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div className="details-disclosure">
      <button
        type="button"
        className="details-disclosure-trigger"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
      >
        <span>{title}</span>
        <span className="details-disclosure-chevron" aria-hidden="true" style={{ transform: open ? 'rotate(180deg)' : 'rotate(0)' }}>▾</span>
      </button>
      {open && <div className="details-disclosure-body">{children}</div>}
    </div>
  );
}
