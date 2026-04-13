import { describe, expect, it } from 'vitest';
import { BOOK_DESIGN_FIELDS } from '../components/blueprint/BookDesignFields';
import { getBlueprintSection } from '../config/blueprintSections';
import { getBlueprintSectionState } from '../utils/blueprintCompletion';

describe('Blueprint structured coverage and completion', () => {
  it('preserves rich structured Blueprint field coverage across section-owned groups', () => {
    const fieldGroups = new Map(BOOK_DESIGN_FIELDS.map((field) => [field.key, field.group]));

    expect(fieldGroups.get('title')).toBe('Premise & Positioning');
    expect(fieldGroups.get('genre')).toBe('Premise & Positioning');
    expect(fieldGroups.get('subgenre')).toBe('Premise & Positioning');
    expect(fieldGroups.get('audience')).toBe('Premise & Positioning');
    expect(fieldGroups.get('premise')).toBe('Premise & Positioning');
    expect(fieldGroups.get('logline')).toBe('Premise & Positioning');
    expect(fieldGroups.get('hook')).toBe('Premise & Positioning');
    expect(fieldGroups.get('thematic_promise')).toBe('Premise & Positioning');
    expect(fieldGroups.get('concept')).toBe('Premise & Positioning');
    expect(fieldGroups.get('synopsis')).toBe('Premise & Positioning');
    expect(fieldGroups.get('structure_model')).toBe('Story Structure');
    expect(fieldGroups.get('central_conflict')).toBe('Story Structure');
    expect(fieldGroups.get('themes')).toBe('Story Structure');
    expect(fieldGroups.get('protagonist')).toBe('Cast');
    expect(fieldGroups.get('setting')).toBe('World & Continuity');
    expect(fieldGroups.get('target_word_count')).toBe('Chapter Spine');
    expect(fieldGroups.get('target_chapters')).toBe('Chapter Spine');
    expect(fieldGroups.get('tone')).toBe('Style & Editorial Intent');
    expect(fieldGroups.get('point_of_view')).toBe('Style & Editorial Intent');
    expect(fieldGroups.get('narrative_style')).toBe('Style & Editorial Intent');
    expect(fieldGroups.get('pacing_feel')).toBe('Style & Editorial Intent');
    expect(fieldGroups.get('reader_experience_goal')).toBe('Style & Editorial Intent');
    expect(fieldGroups.get('stylistic_non_negotiables')).toBe('Style & Editorial Intent');
  });

  it('requires core premise truth before Premise & Positioning can be complete', () => {
    const section = getBlueprintSection('premise_positioning');
    expect(section).toBeDefined();

    const partialState = getBlueprintSectionState(
      section!,
      { artifact_id: 'SPEC-1' },
      {
        title: 'Archive Siege',
        genre: 'Thriller',
        premise: 'A city archive turns predatory.',
        logline: 'A records clerk must stop a truth war.',
        concept: 'Truth as weaponized infrastructure.',
      },
      {
        audience_segment: 'Adult thriller readers',
        promise_statement: 'Escalating institutional paranoia.',
      },
    );

    const completeState = getBlueprintSectionState(
      section!,
      { artifact_id: 'SPEC-1' },
      {
        title: 'Archive Siege',
        genre: 'Thriller',
        audience: 'Adult thriller readers',
        premise: 'A city archive turns predatory.',
        logline: 'A records clerk must stop a truth war.',
        hook: 'Records become the city’s weapon.',
        thematic_promise: 'Truth and control are inseparable.',
        concept: 'Truth as weaponized infrastructure.',
      },
      {
        audience_segment: 'Adult thriller readers',
        promise_statement: 'Escalating institutional paranoia.',
        comps_shape: ['The City & The City', 'The Night Manager'],
      },
    );

    expect(partialState).toBe('in_progress');
    expect(completeState).toBe('complete');
  });

  it('requires more than counts before Chapter Spine can be complete', () => {
    const section = getBlueprintSection('chapter_spine');
    expect(section).toBeDefined();

    const partialState = getBlueprintSectionState(
      section!,
      { artifact_id: 'SPEC-1' },
      { target_chapters: 24, target_word_count: 90000 },
      {
        chapter_count: 24,
        target_word_count: 90000,
      },
    );

    const completeState = getBlueprintSectionState(
      section!,
      { artifact_id: 'SPEC-1' },
      { target_chapters: 24, target_word_count: 90000 },
      {
        chapter_count: 24,
        target_word_count: 90000,
        chapter_targets: ['Set the breach', 'Escalate the audit', 'Break the false record'],
        pov_plan: 'Close third, mostly Maya with occasional archive clerk interludes',
        cliffhanger_cadence: 'Every third chapter closes on a new institutional threat.',
      },
    );

    expect(partialState).toBe('in_progress');
    expect(completeState).toBe('complete');
  });
});

