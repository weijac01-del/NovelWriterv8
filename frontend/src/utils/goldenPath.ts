import type { LaunchInput } from '../components/golden-path/LaunchStep';
import type { GoldenPathRunDetail, RunDetail } from '../types/api';

export function buildSeedIdea(input: LaunchInput): string {
  // Use the human-readable label for the seed idea (AI context prompt).
  // The governed ID travels separately as structure_model_id in the API call.
  const structureHint = input.structureModelLabel.trim()
    ? `Structure: ${input.structureModelLabel.trim()}`
    : '';
  const seedParts = [
    input.seed.trim(),
    input.themes.trim(),
    structureHint,
    input.genre.trim(),
    input.projectName.trim(),
  ].filter(Boolean);
  return seedParts.join('. ') || `${input.projectName.trim()} novel premise.`;
}

export function sessionToRunDetail(session: GoldenPathRunDetail | null): RunDetail | undefined {
  if (!session) return undefined;

  function mapStageStatus(status: string): string {
    return status === 'success' ? 'completed' : status;
  }

  return {
    checkpoint: {
      project_id: session.project_id,
      project_title: session.project_title ?? null,
      status:
        session.status === 'completed'
          ? 'completed'
          : session.status === 'failed'
            ? 'failed'
            : 'running',
      spec_locked: session.spec_locked ?? false,
      revision_applied: session.revision_applied ?? false,
      planning_summary: session.planning_summary ?? null,
      qa_passed: session.qa_passed ?? null,
    },
    timeline: session.stages.map((stage) => ({
      step: stage.stage,
      status: mapStageStatus(stage.status),
      duration_ms: stage.duration_ms ?? null,
    })),
    graph: {
      nodes: session.stages.map((stage) => ({
        id: stage.stage,
        label: stage.stage,
        status: mapStageStatus(stage.status),
        tokens: 0,
        cost: 0,
      })),
      edges: session.stages.slice(1).map((stage, index) => ({
        source: session.stages[index].stage,
        target: stage.stage,
      })),
    },
    issues: session.error
      ? [{ id: `${session.run_id}-error`, severity: 'error', description: session.error }]
      : [],
    continuity: [],
    artifacts: session.artifact_ids,
  };
}
