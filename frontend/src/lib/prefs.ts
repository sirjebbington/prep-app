import type { CategoryCode, MockAnswerIn, MockMode, MockQuestionOut } from '../api/types';

export type ThemeMode = 'light' | 'dark';

const KEYS = {
  theme: 'prep_theme',
  category: 'prep_category',
  sidebarCollapsed: 'prep_sidebar_collapsed',
  skillChecklist: 'prep_skill_checklist',
  activeMock: 'prep_active_mock',
} as const;

export const CATEGORIES: CategoryCode[] = ['UR', 'SEBC', 'SC', 'ST', 'PwD'];

export function getTheme(): ThemeMode {
  try {
    return localStorage.getItem(KEYS.theme) === 'dark' ? 'dark' : 'light';
  } catch {
    return 'light';
  }
}

export function setTheme(theme: ThemeMode): void {
  try {
    localStorage.setItem(KEYS.theme, theme);
  } catch {
    // ignore storage quota errors
  }
  if (theme === 'dark') {
    document.documentElement.classList.add('dark');
  } else {
    document.documentElement.classList.remove('dark');
  }
}

export function getCategory(): CategoryCode {
  try {
    const val = localStorage.getItem(KEYS.category) as CategoryCode | null;
    if (val && CATEGORIES.includes(val)) return val;
  } catch {
    // ignore
  }
  return 'UR';
}

export function setCategory(cat: CategoryCode): void {
  try {
    localStorage.setItem(KEYS.category, cat);
    window.dispatchEvent(new CustomEvent('prep:category-change', { detail: cat }));
  } catch {
    // ignore
  }
}

export function getSidebarCollapsed(): boolean {
  try {
    return localStorage.getItem(KEYS.sidebarCollapsed) === '1';
  } catch {
    return false;
  }
}

export function setSidebarCollapsed(collapsed: boolean): void {
  try {
    localStorage.setItem(KEYS.sidebarCollapsed, collapsed ? '1' : '0');
  } catch {
    // ignore
  }
}

export function getSkillChecklist(): Record<string, boolean> {
  try {
    const raw = localStorage.getItem(KEYS.skillChecklist);
    if (!raw) return {};
    const parsed: unknown = JSON.parse(raw);
    if (parsed && typeof parsed === 'object') {
      return parsed as Record<string, boolean>;
    }
  } catch {
    // ignore
  }
  return {};
}

export function setSkillChecklist(map: Record<string, boolean>): void {
  try {
    localStorage.setItem(KEYS.skillChecklist, JSON.stringify(map));
  } catch {
    // ignore
  }
}

export interface PersistedMockSession {
  mode: MockMode;
  paper_code: string | null;
  year: number | null;
  duration_sec: number;
  full_paper: boolean;
  negative_marking: number;
  questions: MockQuestionOut[];
  answers: Record<string, MockAnswerIn>;
  currentIndex: number;
  startedAtMs: number;
  endsAtMs: number;
}

export function getActiveMock(): PersistedMockSession | null {
  try {
    const raw = localStorage.getItem(KEYS.activeMock);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as PersistedMockSession;
    if (!parsed || !Array.isArray(parsed.questions) || parsed.questions.length === 0) {
      return null;
    }
    return parsed;
  } catch {
    return null;
  }
}

export function setActiveMock(session: PersistedMockSession | null): void {
  try {
    if (session === null) {
      localStorage.removeItem(KEYS.activeMock);
    } else {
      localStorage.setItem(KEYS.activeMock, JSON.stringify(session));
    }
  } catch {
    // ignore
  }
}
