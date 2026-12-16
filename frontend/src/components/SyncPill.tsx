import { useSyncStatus } from '../offline/sync';

interface SyncPillProps {
  compact?: boolean;
}

export function SyncPill({ compact = false }: SyncPillProps) {
  const { online, pendingCount, syncing, triggerSync } = useSyncStatus();

  if (syncing) {
    return (
      <button
        type="button"
        onClick={triggerSync}
        className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-teal-50 text-teal-800 border border-teal-200 dark:bg-teal-950/60 dark:text-teal-200 dark:border-teal-800 transition-colors"
        title="Syncing queued offline changes"
      >
        <span className="w-2 h-2 rounded-full bg-teal-500 animate-pulse" />
        <span>{compact ? 'Syncing' : 'Syncing…'}</span>
      </button>
    );
  }

  if (!online) {
    return (
      <button
        type="button"
        onClick={triggerSync}
        className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-amber-50 text-amber-800 border border-amber-200 dark:bg-amber-950/60 dark:text-amber-200 dark:border-amber-800 transition-colors"
        title="Offline mode — tap to retry sync when back online"
      >
        <span className="w-2 h-2 rounded-full bg-amber-500" />
        <span>
          Offline{pendingCount > 0 ? ` · ${pendingCount} queued` : ''}
        </span>
      </button>
    );
  }

  if (pendingCount > 0) {
    return (
      <button
        type="button"
        onClick={triggerSync}
        className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-amber-50 text-amber-800 border border-amber-200 hover:bg-amber-100 dark:bg-amber-950/60 dark:text-amber-200 dark:border-amber-800 transition-colors"
        title="Tap to sync pending items now"
      >
        <span className="w-2 h-2 rounded-full bg-amber-500" />
        <span>{pendingCount} queued · Sync</span>
      </button>
    );
  }

  return (
    <button
      type="button"
      onClick={triggerSync}
      className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-emerald-50 text-emerald-800 border border-emerald-200/80 hover:bg-emerald-100/80 dark:bg-emerald-950/50 dark:text-emerald-300 dark:border-emerald-800/80 transition-colors"
      title="All reviews and plan updates synced"
    >
      <span className="w-2 h-2 rounded-full bg-emerald-500" />
      <span>Synced</span>
    </button>
  );
}
