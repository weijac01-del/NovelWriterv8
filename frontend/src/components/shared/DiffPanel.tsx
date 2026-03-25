interface DiffPanelProps {
  diff: string;
}

function classifyLine(line: string): 'added' | 'removed' | 'header' | 'context' {
  if (line.startsWith('+++') || line.startsWith('---') || line.startsWith('@@')) return 'header';
  if (line.startsWith('+')) return 'added';
  if (line.startsWith('-')) return 'removed';
  return 'context';
}

export function DiffPanel({ diff }: DiffPanelProps) {
  if (!diff.trim()) {
    return (
      <div className="diff-panel">
        <div className="diff-line context">
          <div className="diff-line-content">No differences found</div>
        </div>
      </div>
    );
  }

  const lines = diff.split('\n');

  return (
    <div className="diff-panel">
      {lines.map((line, i) => {
        const cls = classifyLine(line);
        return (
          <div key={i} className={`diff-line ${cls}`}>
            <div className="diff-line-number">{i + 1}</div>
            <div className="diff-line-content">{line}</div>
          </div>
        );
      })}
    </div>
  );
}
