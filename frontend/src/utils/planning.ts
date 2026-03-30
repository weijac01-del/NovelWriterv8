import { arrayMove } from '@dnd-kit/sortable';

export function reorderChapterIds(
  currentOrder: string[],
  activeId: string,
  overId: string | null,
): string[] {
  if (!overId || activeId === overId) return currentOrder;
  const oldIndex = currentOrder.indexOf(activeId);
  const newIndex = currentOrder.indexOf(overId);
  if (oldIndex < 0 || newIndex < 0) return currentOrder;
  return arrayMove(currentOrder, oldIndex, newIndex);
}
