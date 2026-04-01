import { Command as CommandPrimitive } from 'cmdk';
import { NAVIGATION_ICONS } from '../../lib/icons/navigationIcons';
import type { NavigationIconKey } from '../../lib/icons/navigationIcons';

interface CommandPaletteItemProps {
  icon: NavigationIconKey;
  label: string;
  description?: string;
  keywords?: string[];
  onSelect: () => void;
  testId?: string;
}

export function CommandPaletteItem({ icon, label, description, keywords, onSelect, testId }: CommandPaletteItemProps) {
  const Icon = NAVIGATION_ICONS[icon];

  return (
    <CommandPrimitive.Item
      className="shell-cmdk-item"
      value={label}
      keywords={keywords}
      onSelect={onSelect}
      data-testid={testId}
    >
      <Icon size={16} aria-hidden="true" />
      <span className="shell-cmdk-item-main">
        <span className="shell-cmdk-item-label">{label}</span>
        {description && <span className="shell-cmdk-item-description">{description}</span>}
      </span>
    </CommandPrimitive.Item>
  );
}
