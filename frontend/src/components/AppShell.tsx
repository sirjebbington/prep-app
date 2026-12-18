import React, { useEffect, useState } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import type { CategoryCode } from '../api/types';
import { useAuth } from '../auth/AuthContext';
import { useActiveExam } from '../context/ExamContext';
import {
  CATEGORIES,
  getCategory,
  getSidebarCollapsed,
  setCategory,
  setSidebarCollapsed,
} from '../lib/prefs';
import { InfoTip } from './InfoTip';
import { SyncPill } from './SyncPill';
import { ThemeToggle } from './ThemeToggle';

interface NavItem {
  to: string;
  label: string;
  end?: boolean;
  icon: (active: boolean) => React.ReactNode;
}

const PRIMARY_NAV: NavItem[] = [
  {
    to: '/',
    label: 'Today',
    end: true,
    icon: (active) => (
      <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={active ? '2.2' : '1.8'}>
        <rect x="3" y="4" width="18" height="18" rx="2" />
        <path d="M16 2v4M8 2v4M3 10h18M9 16l2 2 4-4" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    to: '/cards',
    label: 'Cards',
    icon: (active) => (
      <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={active ? '2.2' : '1.8'}>
        <rect x="2" y="6" width="16" height="13" rx="2.5" />
        <path d="M6 6V4.5A2.5 2.5 0 0 1 8.5 2h11A2.5 2.5 0 0 1 22 4.5v9A2.5 2.5 0 0 1 19.5 16H18" strokeLinecap="round" />
      </svg>
    ),
  },
  {
    to: '/pyqs',
    label: 'PYQs',
    icon: (active) => (
      <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={active ? '2.2' : '1.8'}>
        <path d="M9 11l3 3L22 4" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    to: '/resources',
    label: 'Resources',
    icon: (active) => (
      <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={active ? '2.2' : '1.8'}>
        <circle cx="12" cy="12" r="9" />
        <path d="m16.24 7.76-2.12 6.36-6.36 2.12 2.12-6.36 6.36-2.12Z" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    to: '/guide',
    label: 'Guide',
    icon: (active) => (
      <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={active ? '2.2' : '1.8'}>
        <path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
  {
    to: '/stats',
    label: 'Stats',
    icon: (active) => (
      <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={active ? '2.2' : '1.8'}>
        <path d="M18 20V10M12 20V4M6 20v-6" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    ),
  },
];

const ADMIN_NAV: NavItem = {
  to: '/admin',
  label: 'Admin',
  icon: (active) => (
    <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={active ? '2.2' : '1.8'}>
      <path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  ),
};

export function AppShell({ children }: { children: React.ReactNode }) {
  const { role } = useAuth();
  const { exam } = useActiveExam();
  const location = useLocation();
  const [collapsed, setCollapsed] = useState<boolean>(() => getSidebarCollapsed());
  const [category, setCategoryState] = useState<CategoryCode>(() => getCategory());

  useEffect(() => {
    const onCatChange = (e: Event) => {
      const custom = e as CustomEvent<CategoryCode>;
      if (custom.detail) setCategoryState(custom.detail);
    };
    window.addEventListener('prep:category-change', onCatChange);
    return () => window.removeEventListener('prep:category-change', onCatChange);
  }, []);

  const toggleSidebar = () => {
    const next = !collapsed;
    setCollapsed(next);
    setSidebarCollapsed(next);
  };

  const handleCategoryChange = (next: CategoryCode) => {
    setCategoryState(next);
    setCategory(next);
  };

  const desktopNavItems = role === 'admin' ? [...PRIMARY_NAV, ADMIN_NAV] : PRIMARY_NAV;
  const examCode = exam?.code ?? 'OPSC-ASO';

  return (
    <div className="min-h-screen flex flex-col md:flex-row bg-cream-100 dark:bg-stone-950 text-stone-900 dark:text-stone-100">
      {/* Desktop / Tablet Collapsible Left Sidebar */}
      <aside
        className={`hidden md:flex md:flex-col md:sticky md:top-0 md:h-screen shrink-0 border-r border-stone-200/90 dark:border-stone-800 bg-white/95 dark:bg-stone-900/95 transition-all duration-200 ${
          collapsed ? 'w-[76px]' : 'w-60'
        }`}
      >
        <div className="flex items-center justify-between px-3.5 py-4 border-b border-stone-100 dark:border-stone-800">
          <div className="flex items-center gap-2.5 min-w-0">
            <img src="/favicon.svg" alt="" className="w-8 h-8 rounded-lg shrink-0" />
            {!collapsed && (
              <div className="min-w-0">
                <div className="text-sm font-bold text-stone-900 dark:text-stone-50 truncate">
                  ExamPrep
                </div>
                <div className="inline-flex items-center px-1.5 py-0.5 mt-0.5 rounded text-[10px] font-semibold bg-teal-50 dark:bg-teal-950/70 text-teal-800 dark:text-teal-300 border border-teal-200/70 dark:border-teal-800">
                  {examCode}
                </div>
              </div>
            )}
          </div>
          <button
            type="button"
            onClick={toggleSidebar}
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            className="w-8 h-8 inline-flex items-center justify-center rounded-lg text-stone-500 hover:text-stone-900 dark:hover:text-stone-100 hover:bg-stone-100 dark:hover:bg-stone-800 transition-colors shrink-0"
          >
            <svg className="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              {collapsed ? (
                <path d="m9 18 6-6-6-6" strokeLinecap="round" strokeLinejoin="round" />
              ) : (
                <path d="m15 18-6-6 6-6" strokeLinecap="round" strokeLinejoin="round" />
              )}
            </svg>
          </button>
        </div>

        <nav className="flex-1 p-2.5 space-y-1 overflow-y-auto" aria-label="Primary navigation">
          {desktopNavItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              title={collapsed ? item.label : undefined}
              className={({ isActive }) =>
                `flex items-center ${
                  collapsed ? 'justify-center px-2' : 'gap-3 px-3'
                } min-h-[44px] rounded-xl text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-teal-700 text-white shadow-sm'
                    : 'text-stone-600 dark:text-stone-300 hover:bg-cream-100 dark:hover:bg-stone-800 hover:text-stone-900 dark:hover:text-stone-50'
                }`
              }
            >
              {({ isActive }) => (
                <>
                  {item.icon(isActive)}
                  {!collapsed && <span>{item.label}</span>}
                </>
              )}
            </NavLink>
          ))}
        </nav>

        <div className="p-3 border-t border-stone-100 dark:border-stone-800 space-y-2.5">
          {!collapsed && (
            <div className="space-y-1">
              <div className="flex items-center gap-1.5">
                <label
                  htmlFor="sidebar-category"
                  className="block text-[11px] font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400"
                >
                  Qualifying Category
                </label>
                <InfoTip
                  title="Sectional Qualifying Category"
                  align="left"
                  text="Highlights your category's per-paper qualifying minimum in Mocks and Prep Guide (OPSC ASO: UR/SEBC 35%, SC/ST 30%, PwD 28%)."
                />
              </div>
              <select
                id="sidebar-category"
                value={category}
                onChange={(e) => handleCategoryChange(e.target.value as CategoryCode)}
                className="w-full h-9 px-2.5 rounded-lg text-xs font-medium bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-800 dark:text-stone-200 focus:outline-none focus:ring-2 focus:ring-teal-600"
              >
                {CATEGORIES.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>
          )}

          <div className={`flex items-center ${collapsed ? 'flex-col gap-2' : 'justify-between gap-2'}`}>
            <div className="inline-flex items-center gap-1.5">
              <SyncPill compact={collapsed} />
              {!collapsed && (
                <InfoTip
                  title="Offline PWA Sync"
                  align="left"
                  text="Today's study plan and due flashcards are cached in IndexedDB. Reviews taken offline queue locally and flush automatically on reconnect."
                />
              )}
            </div>
            <ThemeToggle />
          </div>
        </div>
      </aside>

      {/* Mobile Compact Top Header */}
      <header className="md:hidden sticky top-0 z-30 pt-safe bg-white/95 dark:bg-stone-900/95 backdrop-blur-md border-b border-stone-200/80 dark:border-stone-800">
        <div className="flex items-center justify-between px-4 min-h-[52px] py-2">
          <div className="flex items-center gap-2 min-w-0">
            <img src="/favicon.svg" alt="" className="w-7 h-7 rounded-lg shrink-0" />
            <span className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-bold bg-teal-50 dark:bg-teal-950/70 text-teal-800 dark:text-teal-300 border border-teal-200/70 dark:border-teal-800 truncate">
              {examCode}
            </span>
          </div>
          <div className="flex items-center gap-2">
            <SyncPill compact />
            <ThemeToggle />
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="flex-1 min-w-0 pb-24 md:pb-8">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-5 sm:py-6">
          {children}
        </div>
      </main>

      {/* Mobile Sticky Bottom Navigation */}
      <nav
        aria-label="Mobile bottom navigation"
        className="md:hidden fixed bottom-0 inset-x-0 z-30 bg-white/95 dark:bg-stone-900/95 backdrop-blur-md border-t border-stone-200 dark:border-stone-800 pb-safe"
      >
        <div className="grid grid-cols-6">
          {PRIMARY_NAV.map((item) => {
            const isMockUnderPyq =
              item.to === '/pyqs' && location.pathname.startsWith('/pyqs');
            return (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) => {
                  const active = isActive || isMockUnderPyq;
                  return `flex flex-col items-center justify-center gap-0.5 min-h-[56px] py-1.5 px-0.5 text-[10px] sm:text-[11px] font-medium transition-colors ${
                    active
                      ? 'text-teal-700 dark:text-teal-400 font-semibold'
                      : 'text-stone-500 dark:text-stone-400'
                  }`;
                }}
              >
                {({ isActive }) => {
                  const active = isActive || isMockUnderPyq;
                  return (
                    <>
                      {item.icon(active)}
                      <span className="truncate max-w-full">{item.label}</span>
                    </>
                  );
                }}
              </NavLink>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
