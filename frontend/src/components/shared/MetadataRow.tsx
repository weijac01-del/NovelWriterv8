import type { ReactNode } from 'react';

interface MetadataRowProps {
  label: string;
  value: ReactNode;
}

export function MetadataRow({ label, value }: MetadataRowProps) {
  return (
    <div className="metadata-row">
      <div className="metadata-label">{label}</div>
      <div className="metadata-value">{value}</div>
    </div>
  );
}
