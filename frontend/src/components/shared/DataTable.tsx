import type { ReactNode } from 'react';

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
  emptyMessage = 'No data available',
  rowKey,
}: DataTableProps<T>) {
  const getRowKey = (row: T, idx: number): string => {
    if (rowKey) return rowKey(row, idx);
    const r = row as Record<string, unknown>;
    return String(
      r['id'] ?? r['checkpoint_id'] ?? r['artifact_id'] ?? idx,
    );
  };

  const getCellDefault = (row: T, key: string): string => {
    const r = row as Record<string, unknown>;
    return String(r[key] ?? '');
  };

  return (
    <table className="data-table">
      <thead>
        <tr>
          {columns.map((col) => (
            <th key={col.key}>{col.label}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {data.length === 0 ? (
          <tr>
            <td colSpan={columns.length} className="data-table-empty">
              {emptyMessage}
            </td>
          </tr>
        ) : (
          data.map((row, idx) => (
            <tr
              key={getRowKey(row, idx)}
              className={onRowClick ? 'clickable' : ''}
              onClick={() => onRowClick?.(row)}
            >
              {columns.map((col) => (
                <td key={col.key}>
                  {col.render ? col.render(row) : getCellDefault(row, col.key)}
                </td>
              ))}
            </tr>
          ))
        )}
      </tbody>
    </table>
  );
}
