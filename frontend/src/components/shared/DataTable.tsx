import type { ReactNode } from 'react';

import { TableShell } from '../ui/table';

export interface Column<T> {
  key: string;
  label: string;
  render?: (row: T) => ReactNode;
}

interface DataTableProps<T> {
  columns: Column<T>[];
  data: T[];
  onRowClick?: (row: T) => void;
  emptyMessage?: string;
  rowKey?: (row: T, index: number) => string;
}

export function DataTable<T>({
  columns,
  data,
  onRowClick,
  emptyMessage = 'No records are available for this view',
  rowKey,
}: DataTableProps<T>) {
  const getRowKey = (row: T, idx: number): string => {
    if (rowKey) return rowKey(row, idx);
    const r = row as Record<string, unknown>;
    return String(
      r['id'] ?? r['artifact_id'] ?? r['checkpoint_id'] ?? idx,
    );
  };

  const getCellDefault = (row: T, key: string): string => {
    const r = row as Record<string, unknown>;
    return String(r[key] ?? '');
  };

  return (
    <TableShell>
      <table className="data-table" style={{ width: '100%', borderCollapse: 'separate', borderSpacing: 0 }}>
        <thead>
          <tr>
            {columns.map((col) => (
              <th
                key={col.key}
                style={{
                  textAlign: 'left',
                  padding: '11px 12px',
                  fontSize: 12,
                  letterSpacing: '0.02em',
                  textTransform: 'uppercase',
                  borderBottom: '1px solid var(--color-border)',
                  background: 'rgba(148, 163, 184, 0.08)',
                }}
              >
                {col.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.length === 0 ? (
            <tr>
              <td colSpan={columns.length} className="data-table-empty" style={{ padding: '18px 12px', textAlign: 'center', opacity: 0.75 }}>
                {emptyMessage}
              </td>
            </tr>
          ) : (
            data.map((row, idx) => (
              <tr
                key={getRowKey(row, idx)}
                className={onRowClick ? 'clickable' : ''}
                onClick={() => onRowClick?.(row)}
                style={{ cursor: onRowClick ? 'pointer' : 'default' }}
                onMouseEnter={(e) => {
                  (e.currentTarget.style.backgroundColor as string) = 'rgba(59, 130, 246, 0.04)';
                }}
                onMouseLeave={(e) => {
                  (e.currentTarget.style.backgroundColor as string) = 'transparent';
                }}
              >
                {columns.map((col) => (
                  <td key={col.key} style={{ padding: '12px', borderBottom: '1px solid var(--color-border)' }}>
                    {col.render ? col.render(row) : getCellDefault(row, col.key)}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </TableShell>
  );
}
