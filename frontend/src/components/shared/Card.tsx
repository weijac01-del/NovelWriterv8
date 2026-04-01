import { useState, type CSSProperties, type ReactNode } from 'react';

import { Surface } from '../ui/surface';
import { cn } from '../../lib/ui/cn';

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

const HEADER_STYLE: CSSProperties = {
  display: 'flex',
  justifyContent: 'space-between',
  alignItems: 'flex-start',
  gap: 16,
  padding: '16px 18px 14px',
  borderBottom: '1px solid var(--color-border)',
};

const BODY_STYLE: CSSProperties = {
  padding: '16px 18px 18px',
};

export function Card({ title, subtitle, actions, children, className = '', collapsible = false, defaultCollapsed = false }: CardProps) {
  const [collapsed, setCollapsed] = useState(defaultCollapsed);

  return (
    <Surface className={cn('card', className)}>
      {(title || actions) && (
        <div className="card-header" style={{ ...HEADER_STYLE, cursor: collapsible ? 'pointer' : 'default' }} onClick={collapsible ? () => setCollapsed((prev) => !prev) : undefined}>
          <div className="card-header-text" style={{ display: 'flex', alignItems: 'flex-start', gap: 10 }}>
            {collapsible && (
              <span aria-hidden="true" style={{ fontSize: 11, marginTop: 3, opacity: 0.65, transition: 'transform 0.15s ease', transform: collapsed ? 'rotate(-90deg)' : 'rotate(0)' }}>
                ▼
              </span>
            )}
            <div>
              {title && <h3 className="card-title" style={{ margin: 0, fontSize: '1rem', letterSpacing: '-0.01em' }}>{title}</h3>}
              {subtitle && <p className="card-subtitle" style={{ margin: '4px 0 0', opacity: 0.8 }}>{subtitle}</p>}
            </div>
          </div>
          {actions && (
            <div className="page-actions" onClick={(e) => e.stopPropagation()} style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 1 }}>
              {actions}
            </div>
          )}
        </div>
      )}
      {(!collapsible || !collapsed) && (
        <div className="card-body" style={BODY_STYLE}>
          {children}
        </div>
      )}
    </Surface>
  );
}
