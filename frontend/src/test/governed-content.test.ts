import { describe, it, expect } from 'vitest';
import {
  extractBlueprintScaffolds,
  extractStructureModels,
  extractPlanningTemplates,
  extractWritingCues,
  selectByFamily,
  selectBySubfamily,
  selectByAssetId,
} from '../hooks/useGovernedContent';
import type { GovernedSurfaceBundle } from '../types/api';

function makeItem(
  overrides: Partial<GovernedSurfaceBundle['items'][number]>,
): GovernedSurfaceBundle['items'][number] {
  return {
    asset_id: 'ASSET-001',
    family: 'templates',
    subfamily: '',
    kind: 'template',
    label: 'Test Item',
    summary: 'A test item',
    visibility: 'user_visible',
    runtime_roles: [],
    source_asset_path: 'content/test.json',
    data: {},
    ...overrides,
  };
}

function makeBundle(items: GovernedSurfaceBundle['items']): GovernedSurfaceBundle {
  return {
    bundle_id: 'test-bundle',
    surface: 'test',
    schema_version: 'content.runtime-bundle.v1',
    description: 'Test bundle',
    compactness_model: {},
    items,
  };
}

describe('selectByFamily', () => {
  it('returns items matching the given family', () => {
    const bundle = makeBundle([
      makeItem({ family: 'structure_models', asset_id: 'SM-001' }),
      makeItem({ family: 'templates', asset_id: 'TPL-001' }),
    ]);
    expect(selectByFamily(bundle, 'structure_models')).toHaveLength(1);
    expect(selectByFamily(bundle, 'structure_models')[0].asset_id).toBe('SM-001');
  });

  it('returns empty array for null bundle', () => {
    expect(selectByFamily(null, 'structure_models')).toEqual([]);
  });
});

describe('selectBySubfamily', () => {
  it('returns items matching both family and subfamily', () => {
    const bundle = makeBundle([
      makeItem({ family: 'templates', subfamily: 'blueprint_sections', asset_id: 'A' }),
      makeItem({ family: 'templates', subfamily: 'planning_templates', asset_id: 'B' }),
    ]);
    const result = selectBySubfamily(bundle, 'templates', 'blueprint_sections');
    expect(result).toHaveLength(1);
    expect(result[0].asset_id).toBe('A');
  });

  it('returns empty array for null bundle', () => {
    expect(selectBySubfamily(null, 'templates', 'blueprint_sections')).toEqual([]);
  });
});

describe('selectByAssetId', () => {
  it('returns the item with matching asset_id', () => {
    const bundle = makeBundle([
      makeItem({ asset_id: 'SM-001' }),
      makeItem({ asset_id: 'SM-002' }),
    ]);
    expect(selectByAssetId(bundle, 'SM-001')?.asset_id).toBe('SM-001');
  });

  it('returns undefined when asset not found', () => {
    const bundle = makeBundle([makeItem({ asset_id: 'SM-001' })]);
    expect(selectByAssetId(bundle, 'MISSING')).toBeUndefined();
  });

  it('returns undefined for null bundle', () => {
    expect(selectByAssetId(null, 'SM-001')).toBeUndefined();
  });
});

describe('extractBlueprintScaffolds', () => {
  it('extracts blueprint_sections templates with field_group_labels', () => {
    const bundle = makeBundle([
      makeItem({
        family: 'templates',
        subfamily: 'blueprint_sections',
        asset_id: 'world_continuity',
        label: 'World & Continuity',
        data: { purpose: 'world building', field_group_labels: ['Setting', 'Rules', 'Consistency'] },
      }),
      makeItem({ family: 'structure_models', asset_id: 'SM-001' }),
    ]);
    const scaffolds = extractBlueprintScaffolds(bundle);
    expect(scaffolds).toHaveLength(1);
    expect(scaffolds[0].assetId).toBe('world_continuity');
    expect(scaffolds[0].fieldGroupLabels).toEqual(['Setting', 'Rules', 'Consistency']);
    expect(scaffolds[0].purpose).toBe('world building');
  });

  it('returns empty array for null bundle', () => {
    expect(extractBlueprintScaffolds(null)).toEqual([]);
  });

  it('ignores items without field_group_labels', () => {
    const bundle = makeBundle([
      makeItem({ family: 'templates', subfamily: 'blueprint_sections', data: {} }),
    ]);
    const scaffolds = extractBlueprintScaffolds(bundle);
    expect(scaffolds[0].fieldGroupLabels).toEqual([]);
  });
});

describe('extractStructureModels', () => {
  it('extracts structure_models items with assetId and stageLabels', () => {
    const bundle = makeBundle([
      makeItem({
        family: 'structure_models',
        asset_id: 'save_the_cat',
        label: 'Save the Cat',
        summary: 'Blake Snyder beat sheet',
        data: { stage_labels: ['Opening Image', 'Setup', 'Catalyst'] },
      }),
      makeItem({
        family: 'structure_models',
        asset_id: 'hero_journey',
        label: "Hero's Journey",
        summary: "Campbell's monomyth",
        data: { stage_labels: ['Ordinary World', 'Call to Adventure'] },
      }),
      makeItem({ family: 'templates', asset_id: 'TPL-001' }),
    ]);
    const models = extractStructureModels(bundle);
    expect(models).toHaveLength(2);
    expect(models[0].assetId).toBe('save_the_cat');
    expect(models[0].stageLabels).toEqual(['Opening Image', 'Setup', 'Catalyst']);
    expect(models[1].assetId).toBe('hero_journey');
  });

  it('returns empty array for null bundle', () => {
    expect(extractStructureModels(null)).toEqual([]);
  });
});

describe('extractPlanningTemplates', () => {
  it('extracts planning_template items from planning_templates subfamily', () => {
    const bundle = makeBundle([
      makeItem({
        family: 'templates',
        subfamily: 'planning_templates',
        kind: 'planning_template',
        asset_id: 'chapter_packet',
        label: 'Chapter Packet',
        summary: 'Chapter drafting guidance',
        data: {
          field_group_labels: ['Opening Hook', 'Scene Goals', 'Turning Point'],
          read_only_surfaces: ['blueprint'],
        },
      }),
      makeItem({ family: 'templates', subfamily: 'blueprint_sections', kind: 'template', asset_id: 'OTHER' }),
    ]);
    const templates = extractPlanningTemplates(bundle);
    expect(templates).toHaveLength(1);
    expect(templates[0].assetId).toBe('chapter_packet');
    expect(templates[0].fieldGroupLabels).toEqual(['Opening Hook', 'Scene Goals', 'Turning Point']);
    expect(templates[0].readOnlySurfaces).toEqual(['blueprint']);
  });

  it('requires kind === planning_template', () => {
    const bundle = makeBundle([
      makeItem({ family: 'templates', subfamily: 'planning_templates', kind: 'other_kind', asset_id: 'A' }),
    ]);
    expect(extractPlanningTemplates(bundle)).toHaveLength(0);
  });

  it('returns empty array for null bundle', () => {
    expect(extractPlanningTemplates(null)).toEqual([]);
  });
});

describe('extractWritingCues', () => {
  it('extracts heuristics with kind compact_reference', () => {
    const bundle = makeBundle([
      makeItem({
        family: 'heuristics',
        subfamily: 'prose',
        kind: 'compact_reference',
        asset_id: 'show_dont_tell',
        label: 'Show Don\'t Tell',
        data: { reminders: ['Use actions', 'Avoid adverbs'] },
      }),
      makeItem({ family: 'heuristics', kind: 'guide', asset_id: 'GUIDE-001' }),
      makeItem({ family: 'templates', kind: 'compact_reference', asset_id: 'TPL-001' }),
    ]);
    const cues = extractWritingCues(bundle);
    expect(cues).toHaveLength(1);
    expect(cues[0].assetId).toBe('show_dont_tell');
    expect(cues[0].reminders).toEqual(['Use actions', 'Avoid adverbs']);
  });

  it('returns empty array for null bundle', () => {
    expect(extractWritingCues(null)).toEqual([]);
  });

  it('returns empty reminders when data.reminders is absent', () => {
    const bundle = makeBundle([
      makeItem({ family: 'heuristics', kind: 'compact_reference', data: {} }),
    ]);
    expect(extractWritingCues(bundle)[0].reminders).toEqual([]);
  });
});
