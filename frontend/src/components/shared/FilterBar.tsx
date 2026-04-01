interface FilterOption {
  label: string;
  value: string;
}

interface FilterConfig {
  label: string;
  value: string;
  options: FilterOption[];
}

interface FilterBarProps {
  filters: FilterConfig[];
  searchValue: string;
  onSearchChange: (value: string) => void;
  onFilterChange: (label: string, value: string) => void;
  onClear: () => void;
}

export function FilterBar({
  filters,
  searchValue,
  onSearchChange,
  onFilterChange,
  onClear,
}: FilterBarProps) {
  const hasActiveFilters = searchValue || filters.some((f) => f.value !== '');

  return (
    <div className="filter-bar" style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap', padding: 10, borderRadius: 12, border: '1px solid var(--color-border)', background: 'rgba(148, 163, 184, 0.06)' }}>
      <input
        type="text"
        className="input"
        placeholder="Search…"
        value={searchValue}
        onChange={(e) => onSearchChange(e.target.value)}
        style={{ minWidth: 220, flex: '1 1 240px', background: 'var(--color-surface)' }}
      />
      {filters.map((filter) => (
        <select
          key={filter.label}
          className="select"
          value={filter.value}
          onChange={(e) => onFilterChange(filter.label, e.target.value)}
          style={{ minWidth: 170, background: 'var(--color-surface)' }}
        >
          <option value="">{filter.label}</option>
          {filter.options.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      ))}
      {hasActiveFilters && (
        <button className="btn btn-ghost btn-sm" onClick={onClear} style={{ marginLeft: 'auto' }}>
          ✕ Clear
        </button>
      )}
    </div>
  );
}
