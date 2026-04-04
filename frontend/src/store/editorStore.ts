import { create } from 'zustand';
import type { Artifact, ValidationError } from '../types/api';

export type EditorMode = 'structured' | 'manuscript' | 'raw' | null;
export type SaveState = 'idle' | 'saving' | 'saved' | 'error';

interface EditorState {
  // Current artifact
  artifact: Artifact | null;
  /** The artifact ID currently loaded — used to guard against cross-artifact state. */
  loadedArtifactId: string | null;
  originalPayload: string;
  editedPayload: string;
  isDirty: boolean;

  // Mode
  mode: EditorMode;
  setMode: (mode: EditorMode) => void;

  // State
  saveState: SaveState;
  saveError: string | null;

  // Validation
  validationErrors: ValidationError[];
  isValidating: boolean;

  // Lock
  isLocked: boolean;

  // Actions
  loadArtifact: (artifact: Artifact) => void;
  /** Reset the store to empty state — call when artifactId changes before new data loads. */
  resetForNewArtifact: () => void;
  updatePayload: (payload: string) => void;
  markSaving: () => void;
  markSaved: () => void;
  markSaveError: (error: string) => void;
  setValidationErrors: (errors: ValidationError[]) => void;
  setValidating: (v: boolean) => void;
  resetDirty: () => void;
  discardChanges: () => void;
}

const INITIAL_STATE = {
  artifact: null,
  loadedArtifactId: null,
  originalPayload: '',
  editedPayload: '',
  isDirty: false,
  mode: null as EditorMode,
  saveState: 'idle' as SaveState,
  saveError: null,
  validationErrors: [] as ValidationError[],
  isValidating: false,
  isLocked: false,
};

export const useEditorStore = create<EditorState>((set) => ({
  ...INITIAL_STATE,

  setMode: (mode) => set({ mode }),

  loadArtifact: (artifact) => {
    const payload = JSON.stringify(artifact, null, 2);
    const artifactId = artifact.metadata?.id ?? null;
    set({
      artifact,
      loadedArtifactId: artifactId,
      originalPayload: payload,
      editedPayload: payload,
      isDirty: false,
      saveState: 'idle',
      saveError: null,
      validationErrors: [],
      isLocked: artifact.lock_status !== 'unlocked',
    });
  },

  resetForNewArtifact: () => set(INITIAL_STATE),

  updatePayload: (payload) =>
    set((s) => ({
      editedPayload: payload,
      isDirty: payload !== s.originalPayload,
    })),

  markSaving: () => set({ saveState: 'saving', saveError: null }),
  markSaved: () => set({ saveState: 'saved', isDirty: false }),
  markSaveError: (error) => set({ saveState: 'error', saveError: error }),

  setValidationErrors: (errors) => set({ validationErrors: errors }),
  setValidating: (v) => set({ isValidating: v }),

  resetDirty: () =>
    set((s) => ({
      originalPayload: s.editedPayload,
      isDirty: false,
      saveState: 'idle',
    })),

  discardChanges: () =>
    set((s) => ({
      editedPayload: s.originalPayload,
      isDirty: false,
      saveState: 'idle',
      validationErrors: [],
    })),
}));
