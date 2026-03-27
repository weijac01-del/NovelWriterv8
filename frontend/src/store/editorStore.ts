import { create } from 'zustand';
import type { Artifact, ValidationError } from '../types/api';

export type EditorMode = 'structured' | 'manuscript' | 'raw';
export type SaveState = 'idle' | 'saving' | 'saved' | 'error';

interface EditorState {
  // Current artifact
  artifact: Artifact | null;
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
  updatePayload: (payload: string) => void;
  markSaving: () => void;
  markSaved: () => void;
  markSaveError: (error: string) => void;
  setValidationErrors: (errors: ValidationError[]) => void;
  setValidating: (v: boolean) => void;
  resetDirty: () => void;
  discardChanges: () => void;
}

export const useEditorStore = create<EditorState>((set) => ({
  artifact: null,
  originalPayload: '',
  editedPayload: '',
  isDirty: false,
  mode: 'structured',
  saveState: 'idle',
  saveError: null,
  validationErrors: [],
  isValidating: false,
  isLocked: false,

  setMode: (mode) => set({ mode }),

  loadArtifact: (artifact) => {
    const payload = JSON.stringify(artifact, null, 2);
    set({
      artifact,
      originalPayload: payload,
      editedPayload: payload,
      isDirty: false,
      saveState: 'idle',
      saveError: null,
      validationErrors: [],
      isLocked: artifact.lock_status === 'locked',
    });
  },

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
