/**
 * ExtraContextModal — Optional supplementary context capture before
 * prompt generation.
 */

import { useState } from 'react';
import * as Dialog from '@radix-ui/react-dialog';

export interface ExtraContextModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSubmit: (extraContext: string) => void;
  onSkip: () => void;
}

export function ExtraContextModal({
  open,
  onOpenChange,
  onSubmit,
  onSkip,
}: ExtraContextModalProps) {
  const [text, setText] = useState('');

  function handleSubmit() {
    onSubmit(text.trim());
    setText('');
  }

  function handleSkip() {
    onSkip();
    setText('');
  }

  return (
    <Dialog.Root open={open} onOpenChange={onOpenChange}>
      <Dialog.Portal>
        <Dialog.Overlay className="dialog-overlay" />
        <Dialog.Content className="dialog-content" aria-describedby="extra-context-description">
          <Dialog.Title>Additional Context (Optional)</Dialog.Title>
          <p id="extra-context-description" className="text-muted">
            Provide any extra notes, references, or constraints for the AI prompt.
            This is optional — you can skip to generate the prompt with Blueprint context only.
          </p>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Add any supplementary context here..."
            rows={6}
            className="v2-extra-context-input"
          />
          <div className="v2-extra-context-actions">
            <button type="button" onClick={handleSubmit} className="btn-primary">
              Include Context
            </button>
            <button type="button" onClick={handleSkip} className="btn-secondary">
              Skip
            </button>
          </div>
          <Dialog.Close asChild>
            <button type="button" className="dialog-close" aria-label="Close">
              ✕
            </button>
          </Dialog.Close>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
