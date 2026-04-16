/**
 * ModeTransitionDialog — modal dialog for switching workflow modes.
 *
 * Shows available modes, highlights consequences, and requires explicit
 * user confirmation before applying a transition.
 */

import { useState } from 'react';
import * as Dialog from '@radix-ui/react-dialog';
import { useModeStore, SUPPORTED_MODES, getFallbackPolicy } from '../../store/modeStore';
import { formatWorkflowMode } from '../../utils/displayLabels';
import type { SupportedMode } from '../../types/api';

interface ModeTransitionDialogProps {
  open: boolean;
  onClose: () => void;
  onConfirm: (targetMode: SupportedMode) => void;
  /** Optional transition warnings returned by the API pre-check. */
  transitionWarnings?: string[];
  /** Optional governance impact description. */
  governanceImpact?: string;
  /** Whether the transition request is in-flight. */
  loading?: boolean;
}

const MODE_COMPARISON: Record<SupportedMode, { strengths: string[]; tradeoffs: string[] }> = {
  hybrid: {
    strengths: [
      'Balanced governance — structure without rigidity',
      'Flexible upstream documents with impact-aware changes',
      'Standard lock posture — lock available but not required before drafting',
      'Moderate planning rigor with optional deeper planning',
    ],
    tradeoffs: [
      'Stale documents produce warnings (not blockers)',
      'Missing recommended documents don\'t block progress',
    ],
  },
  quick_draft: {
    strengths: [
      'Fastest path to a draft with fewer choices',
      'Strongest lock posture — clear governance boundaries',
      'Strict readiness threshold ensures quality',
      'Aggressive stale/blocking enforcement catches issues early',
    ],
    tradeoffs: [
      'Blueprint must be locked before drafting',
      'Stale documents are blocking (must be resolved)',
      'Unlocking produces critical warnings',
      'Less flexibility for upstream changes',
    ],
  },
};

function describeStrictness(mode: SupportedMode): string {
  return mode === 'quick_draft' ? 'Strict readiness gates and blocking stale checks' : 'Standard readiness gates with warning-level stale checks';
}

function describeReview(mode: SupportedMode): string {
  return mode === 'quick_draft' ? 'Strict editorial tolerance; issues escalate earlier' : 'Standard editorial tolerance with balanced escalation';
}

function describeLock(mode: SupportedMode): string {
  return mode === 'quick_draft' ? 'Blueprint lock required before drafting' : 'Blueprint lock recommended but not required before drafting';
}

function describeProgression(mode: SupportedMode): string {
  return mode === 'quick_draft' ? 'Tighter guided progression with fewer optional branches' : 'Guided progression with more optional planning flexibility';
}

/** Inline styles for Dialog.Overlay — provides the backdrop */
const overlayStyle: React.CSSProperties = {
  position: 'fixed',
  inset: 0,
  zIndex: 50,
  background: 'rgba(0, 0, 0, 0.4)',
};

/** Inline styles for Dialog.Content — centered dialog box */
const contentStyle: React.CSSProperties = {
  position: 'fixed',
  top: '50%',
  left: '50%',
  transform: 'translate(-50%, -50%)',
  zIndex: 51,
  background: 'white',
  borderRadius: '0.5rem',
  boxShadow: '0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1)',
  maxWidth: '32rem',
  width: 'calc(100% - 2rem)',
  maxHeight: '80vh',
  overflowY: 'auto',
};

export default function ModeTransitionDialog({
  open,
  onClose,
  onConfirm,
  transitionWarnings = [],
  governanceImpact,
  loading = false,
}: ModeTransitionDialogProps) {
  const currentMode = useModeStore((s) => s.effectiveMode);
  const [selectedMode, setSelectedMode] = useState<SupportedMode | null>(null);

  const targetMode = selectedMode ?? (currentMode === 'hybrid' ? 'quick_draft' : 'hybrid');
  const comparison = MODE_COMPARISON[targetMode];
  const beforeAfterRows = [
    { label: 'Gate strictness', before: describeStrictness(currentMode), after: describeStrictness(targetMode) },
    { label: 'Review expectations', before: describeReview(currentMode), after: describeReview(targetMode) },
    { label: 'Lock posture', before: describeLock(currentMode), after: describeLock(targetMode) },
    { label: 'Progression rules', before: describeProgression(currentMode), after: describeProgression(targetMode) },
  ];

  return (
    <Dialog.Root open={open} onOpenChange={(isOpen) => { if (!isOpen) onClose(); }}>
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 z-50 bg-black/40" style={overlayStyle} />
        <Dialog.Content
          className="bg-white rounded-lg shadow-xl max-w-lg w-full mx-4 max-h-[80vh] overflow-y-auto"
          style={contentStyle}
        >
          <div className="p-6">
            <Dialog.Title asChild>
              <h2 className="text-lg font-semibold mb-2">Change Workflow Mode</h2>
            </Dialog.Title>
            <Dialog.Description className="text-sm text-gray-600 mb-4">
              Switching modes changes governance posture, lock behavior, and readiness requirements across the project.
              Current mode: {formatWorkflowMode(currentMode)}.
            </Dialog.Description>

            {/* Mode selection */}
            <div className="space-y-2 mb-4">
              {SUPPORTED_MODES.map((mode) => {
                const policy = getFallbackPolicy(mode);
                const isActive = mode === currentMode;
                const isTarget = mode === targetMode;
                return (
                  <button
                    key={mode}
                    onClick={() => setSelectedMode(mode)}
                    disabled={isActive}
                    className={`w-full text-left p-3 rounded-lg border transition-colors ${
                      isTarget && !isActive
                        ? 'border-blue-500 bg-blue-50'
                        : isActive
                          ? 'border-gray-300 bg-gray-50 opacity-60 cursor-not-allowed'
                          : 'border-gray-200 hover:border-blue-300'
                    }`}
                    aria-label={`Select ${policy.label} mode`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-medium">{policy.label}</span>
                      {isActive && <span className="text-xs text-gray-500">(current)</span>}
                      {policy.is_default && !isActive && <span className="text-xs text-gray-400">(default)</span>}
                    </div>
                    <p className="text-xs text-gray-600 mt-1">{policy.description}</p>
                  </button>
                );
              })}
            </div>

            {/* What changes */}
            {targetMode !== currentMode && (
              <div className="mb-4">
                <h3 className="text-sm font-medium mb-2">What changes with {formatWorkflowMode(targetMode)}:</h3>
                <div className="border border-gray-200 rounded-lg overflow-hidden mb-3">
                  <table className="w-full text-xs">
                    <thead className="bg-gray-50 text-gray-600">
                      <tr>
                        <th className="text-left p-2">Effect</th>
                        <th className="text-left p-2">Before ({formatWorkflowMode(currentMode)})</th>
                        <th className="text-left p-2">After ({formatWorkflowMode(targetMode)})</th>
                      </tr>
                    </thead>
                    <tbody>
                      {beforeAfterRows.map((row) => (
                        <tr key={row.label} className="border-t border-gray-100">
                          <td className="p-2 font-medium text-gray-700">{row.label}</td>
                          <td className="p-2 text-gray-600">{row.before}</td>
                          <td className="p-2 text-gray-800">{row.after}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div>
                    <p className="font-medium text-green-700 mb-1">Strengths</p>
                    <ul className="space-y-1">
                      {comparison.strengths.map((s, i) => (
                        <li key={i} className="text-gray-600">• {s}</li>
                      ))}
                    </ul>
                  </div>
                  <div>
                    <p className="font-medium text-amber-700 mb-1">Trade-offs</p>
                    <ul className="space-y-1">
                      {comparison.tradeoffs.map((t, i) => (
                        <li key={i} className="text-gray-600">• {t}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            )}

            {/* Transition warnings */}
            {transitionWarnings.length > 0 && (
              <div className="mb-4 bg-amber-50 border border-amber-200 rounded-lg p-3">
                <p className="text-xs font-medium text-amber-800 mb-1">Transition Warnings</p>
                <ul className="text-xs text-amber-700 space-y-1">
                  {transitionWarnings.map((w, i) => (
                    <li key={i}>⚠ {w}</li>
                  ))}
                </ul>
              </div>
            )}

            {governanceImpact && (
              <div className="mb-4 bg-blue-50 border border-blue-200 rounded-lg p-3">
                <p className="text-xs font-medium text-blue-800 mb-1">Governance Impact</p>
                <p className="text-xs text-blue-700">{governanceImpact}</p>
              </div>
            )}

            <p className="text-xs text-gray-500 mb-4">
              Mode changes affect governance posture, lock behavior, readiness requirements, and warnings across the project.
            </p>
          </div>

          {/* Actions */}
          <div className="flex justify-end gap-2 p-4 border-t">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-sm text-gray-700 border border-gray-300 rounded-lg hover:bg-gray-50"
              disabled={loading}
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={() => onConfirm(targetMode)}
              disabled={targetMode === currentMode || loading}
              className="px-4 py-2 text-sm text-white bg-blue-600 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Switching…' : `Switch to ${formatWorkflowMode(targetMode)}`}
            </button>
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
