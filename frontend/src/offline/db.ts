import { openDB, type DBSchema, type IDBPDatabase } from 'idb';
import type { BatchReviewItemIn, PlanDayPatchIn } from '../api/types';

export type KvKey = 'dueSnapshot' | 'todayPlan' | 'activeExam' | 'resourcesSnapshot';

export type OutboxItem =
  | {
      kind: 'review';
      payload: BatchReviewItemIn;
      created_at: string;
    }
  | {
      kind: 'plan_patch';
      payload: {
        dayId: number;
        patch: PlanDayPatchIn;
      };
      created_at: string;
    };

interface PrepAppDB extends DBSchema {
  kv: {
    key: string;
    value: unknown;
  };
  outbox: {
    key: number;
    value: OutboxItem;
  };
}

let dbPromise: Promise<IDBPDatabase<PrepAppDB>> | null = null;

export function getDb(): Promise<IDBPDatabase<PrepAppDB>> {
  if (!dbPromise) {
    dbPromise = openDB<PrepAppDB>('prep-app-db', 1, {
      upgrade(db) {
        if (!db.objectStoreNames.contains('kv')) {
          db.createObjectStore('kv');
        }
        if (!db.objectStoreNames.contains('outbox')) {
          db.createObjectStore('outbox', { autoIncrement: true });
        }
      },
    });
  }
  return dbPromise;
}

export async function kvGet<T>(key: KvKey): Promise<T | null> {
  try {
    const db = await getDb();
    const val = await db.get('kv', key);
    return (val as T | undefined) ?? null;
  } catch {
    return null;
  }
}

export async function kvSet<T>(key: KvKey, value: T): Promise<void> {
  try {
    const db = await getDb();
    await db.put('kv', value, key);
  } catch {
    // ignore indexeddb failures in private mode
  }
}

export async function outboxAdd(item: OutboxItem): Promise<number> {
  const db = await getDb();
  return db.add('outbox', item);
}

export async function outboxList(): Promise<Array<{ key: number; item: OutboxItem }>> {
  try {
    const db = await getDb();
    const tx = db.transaction('outbox', 'readonly');
    const entries: Array<{ key: number; item: OutboxItem }> = [];
    let cursor = await tx.store.openCursor();
    while (cursor) {
      entries.push({ key: cursor.key, item: cursor.value });
      cursor = await cursor.continue();
    }
    await tx.done;
    return entries;
  } catch {
    return [];
  }
}

export async function outboxCount(): Promise<number> {
  try {
    const db = await getDb();
    return await db.count('outbox');
  } catch {
    return 0;
  }
}

export async function outboxDeleteMany(keys: number[]): Promise<void> {
  if (keys.length === 0) return;
  const db = await getDb();
  const tx = db.transaction('outbox', 'readwrite');
  for (const key of keys) {
    await tx.store.delete(key);
  }
  await tx.done;
}
