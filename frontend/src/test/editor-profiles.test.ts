import { describe, expect, it } from 'vitest';
import { supportsEditorProfileRequest } from '../utils/editorProfiles';

describe('supportsEditorProfileRequest', () => {
  it('rejects known non-editable artifact types', () => {
    expect(supportsEditorProfileRequest('EXPORT-000001', 'export_bundle')).toBe(false);
    expect(supportsEditorProfileRequest('BRIEF-000001', 'chapter_brief')).toBe(false);
  });

  it('accepts supported editable artifact types', () => {
    expect(supportsEditorProfileRequest('SPEC-000001', 'novel_spec')).toBe(true);
    expect(supportsEditorProfileRequest('MANU-000001', 'manuscript')).toBe(true);
    expect(supportsEditorProfileRequest('NODE-1', 'scene_plan')).toBe(true);
  });
});
