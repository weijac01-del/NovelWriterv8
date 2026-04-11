import { describe, it, expect, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderWithProviders } from './utils';
import { BlueprintPage } from '../pages/BlueprintPage';

vi.mock('../api/client', () => ({
  getArtifacts: vi.fn().mockResolvedValue({
    artifacts: [{ artifact_id: 'SPEC-001', type: 'novel_spec', lock_status: 'unlocked', revision_count: 1, updated_at: '2026-01-01T00:00:00Z' }],
  }),
  getArtifactDetail: vi.fn().mockResolvedValue({ artifact: { title: 'A Novel' } }),
  saveArtifact: vi.fn().mockResolvedValue({ artifact_id: 'SPEC-001', artifact: {} }),
  listChildDocuments: vi.fn().mockResolvedValue({ documents: [], total: 0 }),
  saveChildDocument: vi.fn().mockResolvedValue({ project_id: 'PROJ-001', document_type: 'character_document', document: {} }),
}));

vi.mock('../hooks/useResolvedProject', () => ({
  useResolvedProject: () => ({
    currentProjectId: 'PROJ-001',
    currentProjectTitle: 'Test Novel',
    requestedProjectId: 'PROJ-001',
    resolution: 'resolved',
    hasProject: true,
  }),
}));

vi.mock('../hooks/useProjectHandoffState', () => ({
  useProjectHandoffState: () => ({ handoff: { spec_locked: false }, isExportReady: false }),
}));

describe('blueprint child payload truth', () => {
  it('creates child documents with conservative governance defaults and real Blueprint linkage', async () => {
    const { saveChildDocument } = await import('../api/client');
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-create-character_summary'));
    await waitFor(() => expect(vi.mocked(saveChildDocument)).toHaveBeenCalled());
    const payload = vi.mocked(saveChildDocument).mock.lastCall?.[2] as Record<string, unknown>;
    expect(payload.parent_blueprint_id).toBe('SPEC-001');
    expect(payload.governance).toEqual(expect.objectContaining({
      lifecycle_state: 'draft',
      review_state: 'unreviewed',
      governing_state: 'non_governing',
      readiness_state: 'not_checked',
      export_state: 'not_ready',
    }));
    expect(payload.dependencies).toEqual(expect.arrayContaining([
      expect.objectContaining({
        impact_level: 'advisory',
        freshness_state: 'stale',
        reconcile_state: 'required',
      }),
    ]));
  });

  it('normalizes temporary nested ids once and keeps stable ids stable across save cycles', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    vi.mocked(listChildDocuments).mockResolvedValueOnce({
      documents: [{
        metadata: { id: 'CD-001', type: 'character_document', status: 'draft', version: 'v0.1', created: '', updated: '' },
        characters: [{ character_id: 'char_tmp_1', name: 'Alice', role: '', wants: '', needs: '', wound: '', arc: '' }],
        relationships: [{ relationship_id: 'rel_tmp_1', character_ids: ['char_tmp_1'], label: 'Bond', dynamic: '', public_face: '', hidden_tension: '', constraints: [] }],
      }],
      total: 1,
    } as never);
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-edit-child-doc-character_summary'));
    await user.click(screen.getByTestId('blueprint-save-child-doc-character_summary'));
    await waitFor(() => expect(vi.mocked(saveChildDocument)).toHaveBeenCalled());
    const firstBody = vi.mocked(saveChildDocument).mock.lastCall?.[2] as Record<string, unknown>;
    const firstCharacterId = (firstBody.characters as Array<Record<string, string>>)[0].character_id;
    const firstRelationshipId = (firstBody.relationships as Array<Record<string, string>>)[0].relationship_id;
    expect(firstCharacterId).toMatch(/^CHAR-/);
    expect(firstRelationshipId).toMatch(/^REL-/);

    vi.mocked(listChildDocuments).mockResolvedValueOnce({
      documents: [{
        metadata: { id: 'CD-001', type: 'character_document', status: 'draft', version: 'v0.2', created: '', updated: '' },
        characters: [{ character_id: firstCharacterId, name: 'Alice', role: '', wants: '', needs: '', wound: '', arc: '' }],
        relationships: [{ relationship_id: firstRelationshipId, character_ids: [firstCharacterId], label: 'Bond', dynamic: '', public_face: '', hidden_tension: '', constraints: [] }],
      }],
      total: 1,
    } as never);
    vi.mocked(saveChildDocument).mockClear();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-edit-child-doc-character_summary'));
    await user.click(screen.getByTestId('blueprint-save-child-doc-character_summary'));
    await waitFor(() => expect(vi.mocked(saveChildDocument)).toHaveBeenCalled());
    const secondBody = vi.mocked(saveChildDocument).mock.lastCall?.[2] as Record<string, unknown>;
    expect((secondBody.characters as Array<Record<string, string>>)[0].character_id).toBe(firstCharacterId);
    expect((secondBody.relationships as Array<Record<string, string>>)[0].relationship_id).toBe(firstRelationshipId);
    expect((secondBody.relationships as Array<Record<string, string[]>>)[0].character_ids[0]).toBe(firstCharacterId);
  });

  it('keeps stable world rule ids stable on repeat saves after first normalization', async () => {
    const { listChildDocuments, saveChildDocument } = await import('../api/client');
    vi.mocked(listChildDocuments).mockResolvedValueOnce({
      documents: [{
        metadata: { id: 'CD-010', type: 'world_setting', status: 'draft', version: 'v0.1', created: '', updated: '' },
        setting_overview: '',
        locations: [],
        rules: [],
        world_rules: [{ rule_id: 'tmp-rule-1', domain: 'magic', rule: '', cost: '', exception: '', enforcement_notes: '' }],
      }],
      total: 1,
    } as never);
    const user = userEvent.setup();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-edit-child-doc-world_notes'));
    await user.click(screen.getByTestId('blueprint-save-child-doc-world_notes'));
    await waitFor(() => expect(vi.mocked(saveChildDocument)).toHaveBeenCalled());
    const firstBody = vi.mocked(saveChildDocument).mock.lastCall?.[2] as Record<string, unknown>;
    const normalizedRuleId = (firstBody.world_rules as Array<Record<string, string>>)[0].rule_id;
    expect(normalizedRuleId).toMatch(/^RULE-/);

    vi.mocked(listChildDocuments).mockResolvedValueOnce({
      documents: [{
        metadata: { id: 'CD-010', type: 'world_setting', status: 'draft', version: 'v0.2', created: '', updated: '' },
        setting_overview: '',
        locations: [],
        rules: [],
        world_rules: [{ rule_id: normalizedRuleId, domain: 'magic', rule: '', cost: '', exception: '', enforcement_notes: '' }],
      }],
      total: 1,
    } as never);
    vi.mocked(saveChildDocument).mockClear();
    renderWithProviders(<BlueprintPage />);
    await user.click(await screen.findByTestId('blueprint-edit-child-doc-world_notes'));
    await user.click(screen.getByTestId('blueprint-save-child-doc-world_notes'));
    await waitFor(() => expect(vi.mocked(saveChildDocument)).toHaveBeenCalled());
    const secondBody = vi.mocked(saveChildDocument).mock.lastCall?.[2] as Record<string, unknown>;
    expect((secondBody.world_rules as Array<Record<string, string>>)[0].rule_id).toBe(normalizedRuleId);
  });
});
