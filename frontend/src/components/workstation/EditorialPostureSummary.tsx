interface Props {
  editorialPosture: Record<string, unknown>;
}

const asStringArray = (value: unknown): string[] => {
  if (!Array.isArray(value)) return [];
  return value.filter((item): item is string => typeof item === 'string' && item.length > 0);
};

export function EditorialPostureSummary({ editorialPosture }: Props) {
  const revisionPriorities = asStringArray(editorialPosture.revision_priorities);
  const nonRegressionConstraints = asStringArray(editorialPosture.non_regression_constraints);
  const requiredReleaseArtifacts = asStringArray(
    (editorialPosture.release_bundle as Record<string, unknown> | undefined)?.required_artifacts,
  );

  return (
    <>
      {revisionPriorities.length > 0 && <p className="text-xs text-muted">Revision priorities: {revisionPriorities.join(', ')}</p>}
      {nonRegressionConstraints.length > 0 && <p className="text-xs text-muted">Must-preserve elements: {nonRegressionConstraints.join(', ')}</p>}
      {requiredReleaseArtifacts.length > 0 && <p className="text-xs text-muted">Final package requires: {requiredReleaseArtifacts.join(', ')}</p>}
    </>
  );
}
