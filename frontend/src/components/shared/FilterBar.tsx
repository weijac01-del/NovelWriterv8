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
    <div className="filter-bar">
      <input
        type="text"
        className="input"
        placeholder="Search…"
        value={searchValue}
        onChange={(e) => onSearchChange(e.target.value)}
      />
      {filters.map((filter) => (
        <select
          key={filter.label}
          className="select"
          value={filter.value}
          onChange={(e) => onFilterChange(filter.label, e.target.value)}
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
        <button className="btn btn-ghost btn-sm" onClick={onClear}>
          ✕ Clear
        </button>
      )}
    </div>
  );
}
