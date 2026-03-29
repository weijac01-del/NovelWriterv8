import { useState, type ReactNode } from 'react';

interface CardProps {
  title?: string;
  subtitle?: string;
  actions?: ReactNode;
  children: ReactNode;
  className?: string;
  /** When true, the card body can be collapsed via a toggle in the header. */
  collapsible?: boolean;
  /** Initial collapsed state. Only used when `collapsible` is true. */
  defaultCollapsed?: boolean;
}

export function Card({ title, subtitle, actions, children, className = '', collapsible = false, defaultCollapsed = false }: CardProps) {
  const [collapsed, setCollapsed] = useState(defaultCollapsed);

  return (
    <div className={`card ${className}`}>
      {(title || actions) && (
        <div className="card-header" style={collapsible ? { cursor: 'pointer' } : undefined} onClick={collapsible ? () => setCollapsed((prev) => !prev) : undefined}>
          <div className="card-header-text" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            {collapsible && <span style={{ fontSize: 12, transition: 'transform 0.15s', transform: collapsed ? 'rotate(-90deg)' : 'rotate(0)' }}>▼</span>}
            <div>
              {title && <h3 className="card-title">{title}</h3>}
              {subtitle && <p className="card-subtitle">{subtitle}</p>}
            </div>
          </div>
          {actions && <div className="page-actions" onClick={(e) => e.stopPropagation()}>{actions}</div>}
        </div>
      )}
      {(!collapsible || !collapsed) && <div className="card-body">{children}</div>}
    </div>
  );
}
