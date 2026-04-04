interface RevisionTimelineProps {
  revisions: string[];
  current: string;
  onSelect: (rev: string) => void;
}

export function RevisionTimeline({ revisions, current, onSelect }: RevisionTimelineProps) {
  if (revisions.length === 0) {
    return <p className="text-muted text-sm">This is the first saved version.</p>;
  }

  return (
    <div className="revision-timeline">
      {revisions.map((rev, index) => (
        <div
          key={rev}
          className={`revision-item ${rev === current ? 'current' : ''}`}
          onClick={() => onSelect(rev)}
        >
          <span className="revision-dot" />
          <span className="revision-label">Version {index + 1}: {rev}</span>
        </div>
      ))}
    </div>
  );
}
