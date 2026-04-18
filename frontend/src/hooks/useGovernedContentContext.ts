import { useContext } from 'react';
import {
  GovernedContentContext,
  type GovernedContentContextValue,
} from '../components/governed/GovernedContentContext';

/**
 * Access governed surface bundles loaded by GovernedContentProvider.
 *
 * When `loading` is true, all bundles are null — surfaces must handle this.
 * When a bundle is null after loading, `errors[surface]` explains why.
 * Surfaces must not silently fall through to hardcoded sources as if nothing
 * happened; they must use the governed bundle when available and operate in
 * explicitly degraded mode when it is not.
 */
export function useGovernedContent(): GovernedContentContextValue {
  return useContext(GovernedContentContext);
}
