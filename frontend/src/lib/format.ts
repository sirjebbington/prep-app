import type { SyllabusTreeNodeOut } from '../api/types';

export function formatPaperCode(code: string | null | undefined): string {
  if (!code) return 'General';
  const map: Record<string, string> = {
    paper_1: 'Paper I',
    paper_2: 'Paper II',
    paper_3: 'Paper III',
    paper_4: 'Paper IV',
  };
  return map[code] ?? code.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}

export function formatDurationSec(totalSec: number): string {
  const safe = Math.max(0, Math.floor(totalSec));
  const hrs = Math.floor(safe / 3600);
  const mins = Math.floor((safe % 3600) / 60);
  const secs = safe % 60;
  const mm = String(mins).padStart(2, '0');
  const ss = String(secs).padStart(2, '0');
  if (hrs > 0) {
    return `${hrs}:${mm}:${ss}`;
  }
  return `${mm}:${ss}`;
}

export function formatMinutes(mins: number): string {
  const safe = Math.max(0, Math.round(mins));
  if (safe < 60) return `${safe}m`;
  const h = Math.floor(safe / 60);
  const m = safe % 60;
  return m > 0 ? `${h}h ${m}m` : `${h}h`;
}

export function formatDateShort(isoDate: string): string {
  try {
    const parts = isoDate.slice(0, 10).split('-').map(Number);
    if (parts.length === 3 && !parts.some(Number.isNaN)) {
      const d = new Date(parts[0], parts[1] - 1, parts[2]);
      return d.toLocaleDateString(undefined, {
        weekday: 'short',
        month: 'short',
        day: 'numeric',
      });
    }
    const d = new Date(isoDate);
    return d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
  } catch {
    return isoDate;
  }
}

export function formatDateTimeShort(iso: string): string {
  try {
    const d = new Date(iso);
    return d.toLocaleString(undefined, {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return iso;
  }
}

export function toLocalIsoDate(d: Date): string {
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

export function addDaysLocal(base: Date, days: number): Date {
  const copy = new Date(base.getFullYear(), base.getMonth(), base.getDate());
  copy.setDate(copy.getDate() + days);
  return copy;
}

export function makeClientReviewId(): string {
  if (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID();
  }
  return `rev-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
}

export interface FlatTopicItem {
  id: string;
  title: string;
  title_local: string | null;
  paper_code: string | null;
  paper_title: string;
  subject_id: string | null;
  subject_title: string;
}

export function flattenSyllabusTopics(tree: SyllabusTreeNodeOut[]): FlatTopicItem[] {
  const out: FlatTopicItem[] = [];
  for (const paper of tree) {
    for (const subj of paper.children) {
      if (subj.level === 'topic') {
        out.push({
          id: subj.id,
          title: subj.title,
          title_local: subj.title_local,
          paper_code: subj.paper_code ?? paper.paper_code,
          paper_title: paper.title,
          subject_id: null,
          subject_title: '',
        });
      } else {
        for (const topic of subj.children) {
          out.push({
            id: topic.id,
            title: topic.title,
            title_local: topic.title_local,
            paper_code: topic.paper_code ?? subj.paper_code ?? paper.paper_code,
            paper_title: paper.title,
            subject_id: subj.id,
            subject_title: subj.title,
          });
        }
      }
    }
  }
  return out;
}
