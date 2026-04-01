import type { CSSProperties, ReactNode } from 'react';

import { cn } from '../../lib/ui/cn';

interface SurfaceProps {
  children: ReactNode;
  className?: string;
  style?: CSSProperties;
}

const BASE_SURFACE_STYLE: CSSProperties = {
  border: '1px solid var(--color-border)',
  borderRadius: 14,
  background: 'var(--color-surface)',
  boxShadow: '0 1px 2px rgba(15, 23, 42, 0.06), 0 8px 20px rgba(15, 23, 42, 0.04)',
};

export function Surface({ children, className, style }: SurfaceProps) {
  return (
    <div className={cn('ui-surface', className)} style={{ ...BASE_SURFACE_STYLE, ...style }}>
      {children}
    </div>
  );
}
