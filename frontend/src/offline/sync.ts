import { useCallback, useEffect, useState } from 'react';
import { api, ApiError } from '../api/client';
import type { BatchReviewItemIn, BatchReviewOut, PlanDayOut, PlanDayPatchIn } from '../api/types';
import { outboxAdd, outboxCount, outboxDeleteMany, outboxList, type OutboxItem } from './db';

interface SyncState {
  online: boolean;
  pendingCount: number;
  syncing: boolean;
}

const listeners = new Set<(state: SyncState) => void>();
let currentState: SyncState = {
  online: typeof navigator !== 'undefined' ? navigator.onLine : true,
  pendingCount: 0,
  syncing: false,
};
let flushInFlight: Promise<void> | null = null;
let initialized = false;

function emit(): void {
  const snapshot = { ...currentState };
  for (const fn of listeners) {
    fn(snapshot);
  }
}

async function refreshPendingCount(): Promise<void> {
  const count = await outboxCount();
  if (count !== currentState.pendingCount) {
    currentState = { ...currentState, pendingCount: count };
    emit();
  }
}

export async function enqueue(kind: 'review', payload: BatchReviewItemIn): Promise<void>;
export async function enqueue(
  kind: 'plan_patch',
  payload: { dayId: number; patch: PlanDayPatchIn }
): Promise<void>;
export async function enqueue(
  kind: OutboxItem['kind'],
  payload: BatchReviewItemIn | { dayId: number; patch: PlanDayPatchIn }
): Promise<void> {
  const item = {
    kind,
    payload,
    created_at: new Date().toISOString(),
  } as OutboxItem;
  await outboxAdd(item);
  await refreshPendingCount();
  if (typeof navigator !== 'undefined' && navigator.onLine) {
    void flush();
  }
}

export async function flush(): Promise<void> {
  if (typeof navigator !== 'undefined' && !navigator.onLine) {
    await refreshPendingCount();
    return;
  }
  if (flushInFlight) {
    return flushInFlight;
  }

  flushInFlight = (async () => {
    const entries = await outboxList();
    if (entries.length === 0) {
      currentState = { ...currentState, pendingCount: 0, syncing: false };
      emit();
      return;
    }

    currentState = { ...currentState, syncing: true, pendingCount: entries.length };
    emit();

    try {
      // 1. Batch all review entries into POST /cards/reviews/batch
      const reviewEntries = entries.filter(
        (e): e is { key: number; item: Extract<OutboxItem, { kind: 'review' }> } =>
          e.item.kind === 'review'
      );

      if (reviewEntries.length > 0) {
        try {
          await api<BatchReviewOut>('/cards/reviews/batch', {
            method: 'POST',
            body: { reviews: reviewEntries.map((e) => e.item.payload) },
          });
          await outboxDeleteMany(reviewEntries.map((e) => e.key));
        } catch (err) {
          // Drop only if client payload error (400/422), keep on network/auth/5xx
          if (err instanceof ApiError && (err.status === 400 || err.status === 422)) {
            await outboxDeleteMany(reviewEntries.map((e) => e.key));
          }
        }
      }

      // 2. Coalesce plan_patch entries per dayId (last-write-wins merging fields)
      const planEntries = entries.filter(
        (e): e is { key: number; item: Extract<OutboxItem, { kind: 'plan_patch' }> } =>
          e.item.kind === 'plan_patch'
      );

      if (planEntries.length > 0) {
        const grouped = new Map<
          number,
          { keys: number[]; mergedPatch: PlanDayPatchIn }
        >();
        for (const entry of planEntries) {
          const { dayId, patch } = entry.item.payload;
          const existing = grouped.get(dayId);
          if (existing) {
            existing.keys.push(entry.key);
            existing.mergedPatch = {
              ...existing.mergedPatch,
              ...patch,
            };
          } else {
            grouped.set(dayId, {
              keys: [entry.key],
              mergedPatch: { ...patch },
            });
          }
        }

        for (const [dayId, group] of grouped.entries()) {
          try {
            await api<PlanDayOut>(`/plans/days/${dayId}`, {
              method: 'PATCH',
              body: group.mergedPatch,
            });
            await outboxDeleteMany(group.keys);
          } catch (err) {
            if (err instanceof ApiError && (err.status === 400 || err.status === 404 || err.status === 422)) {
              await outboxDeleteMany(group.keys);
            }
          }
        }
      }
    } finally {
      const remaining = await outboxCount();
      currentState = { ...currentState, syncing: false, pendingCount: remaining };
      emit();
    }
  })().finally(() => {
    flushInFlight = null;
  });

  return flushInFlight;
}

export function initSyncEngine(): void {
  if (initialized || typeof window === 'undefined') return;
  initialized = true;

  const handleOnline = () => {
    currentState = { ...currentState, online: true };
    emit();
    void flush();
  };

  const handleOffline = () => {
    currentState = { ...currentState, online: false };
    emit();
  };

  window.addEventListener('online', handleOnline);
  window.addEventListener('offline', handleOffline);

  void refreshPendingCount().then(() => {
    if (navigator.onLine) {
      void flush();
    }
  });

  window.setInterval(() => {
    if (navigator.onLine) {
      void flush();
    }
  }, 60_000);
}

export function useSyncStatus(): {
  online: boolean;
  pendingCount: number;
  syncing: boolean;
  triggerSync: () => void;
} {
  const [state, setState] = useState<SyncState>(() => ({ ...currentState }));

  useEffect(() => {
    initSyncEngine();
    listeners.add(setState);
    void refreshPendingCount();
    setState({ ...currentState });
    return () => {
      listeners.delete(setState);
    };
  }, []);

  const triggerSync = useCallback(() => {
    void flush();
  }, []);

  return {
    online: state.online,
    pendingCount: state.pendingCount,
    syncing: state.syncing,
    triggerSync,
  };
}
