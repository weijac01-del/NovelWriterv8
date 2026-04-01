import type { ReactNode } from 'react';

import { cn } from '../../lib/ui/cn';

interface TableShellProps {
  children: ReactNode;
  className?: string;
}

export function TableShell({ children, className }: TableShellProps) {
  return <div className={cn('ui-table-shell', className)} style={{ overflowX: 'auto' }}>{children}</div>;
}
