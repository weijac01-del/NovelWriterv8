/**
 * PromptGenerationAction — "Create Import Prompt" action button
 * for Planning Studio documents.
 */

import { useState } from 'react';
import type { PlanningDocumentKind } from '../../../planning/authority';

export interface PromptGenerationActionProps {
  projectId: string;
  documentKind: PlanningDocumentKind;
  documentId: string;
  documentLabel: string;
  onGenerate: (extraContext?: string) => Promise<{ content: string; filename: string }>;
}

export function PromptGenerationAction({
  documentLabel,
  onGenerate,
}: PromptGenerationActionProps) {
  const [state, setState] = useState<'idle' | 'generating' | 'error'>('idle');
  const [errorMessage, setErrorMessage] = useState('');

  async function handleGenerate() {
    setState('generating');
    setErrorMessage('');
    try {
      const { content, filename } = await onGenerate();
      // Trigger browser download
      const blob = new Blob([content], { type: 'text/markdown' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(url);
      setState('idle');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Prompt generation failed';
      setErrorMessage(message);
      setState('error');
    }
  }

  return (
    <div className="v2-prompt-action">
      <button
        type="button"
        onClick={handleGenerate}
        disabled={state === 'generating'}
        className="btn-secondary"
      >
        {state === 'generating' ? 'Generating...' : 'Create Import Prompt'}
      </button>
      {state === 'error' && (
        <p className="text-error" role="alert">{errorMessage}</p>
      )}
      <p className="text-muted text-sm">
        Generate an AI prompt for: {documentLabel}
      </p>
    </div>
  );
}
