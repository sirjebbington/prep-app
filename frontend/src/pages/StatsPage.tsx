import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import type { CategoryCode, ConfidenceLevel, DashboardStatsOut } from '../api/types';
import { useAuth } from '../auth/AuthContext';
import { InfoTip } from '../components/InfoTip';
import { PhaseBadge } from '../components/PhaseBadge';
import { SimpleBarChart } from '../components/SimpleBarChart';
import { ThemeToggle } from '../components/ThemeToggle';
import {
  formatDateShort,
  formatDateTimeShort,
  formatMinutes,
  formatPaperCode,
} from '../lib/format';
import { CATEGORIES, getCategory, setCategory } from '../lib/prefs';

const CONFIDENCE_LABELS: Record<ConfidenceLevel, string> = {
  sure: 'Sure',
  fifty_fifty: '50-50',
  guess: 'Guess',
  skip: 'Skip',
};

export function StatsPage() {
  const { role, logout } = useAuth();
  const navigate = useNavigate();

  const [stats, setStats] = useState<DashboardStatsOut | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [category, setCategoryState] = useState<CategoryCode>(() => getCategory());

  const loadStats = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api<DashboardStatsOut>('/stats/dashboard');
      setStats(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load statistics');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadStats();
  }, [loadStats]);

  useEffect(() => {
    const onCat = (e: Event) => {
      const ce = e as CustomEvent<CategoryCode>;
      if (ce.detail) setCategoryState(ce.detail);
    };
    window.addEventListener('prep:category-change', onCat);
    return () => window.removeEventListener('prep:category-change', onCat);
  }, []);

  const handleCategoryChange = (next: CategoryCode) => {
    setCategoryState(next);
    setCategory(next);
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  if (loading) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
          {[1, 2, 3, 4].map((i) => (
            <div
              key={i}
              className="h-28 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800"
            />
          ))}
        </div>
        <div className="h-64 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800" />
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-stone-900 dark:text-stone-50">
            Progress &amp; Analytics
          </h1>
          <p className="text-xs sm:text-sm text-stone-500 dark:text-stone-400">
            {stats?.exam_name ?? 'Active exam'} — coverage, confidence calibration, and retention.
          </p>
        </div>
        <button
          type="button"
          onClick={() => {
            void loadStats();
          }}
          className="min-h-[40px] px-3.5 rounded-xl text-xs font-semibold border border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-900 text-stone-700 dark:text-stone-200 hover:bg-stone-100 dark:hover:bg-stone-800"
        >
          Refresh
        </button>
      </div>

      {error && (
        <div className="rounded-xl p-4 bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-800 text-sm text-rose-800 dark:text-rose-200">
          {error}
        </div>
      )}

      {stats && (
        <>
          {/* 4 Top Summary Cards */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
            {/* Countdown */}
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-4 shadow-sm">
              <div className="text-xs font-semibold uppercase tracking-wide text-stone-500 dark:text-stone-400 inline-flex items-center gap-1.5">
                <span>Countdown</span>
                <InfoTip
                  title="Exam Countdown"
                  align="left"
                  text="Days left until your active study plan's target exam date (IST). FSRS also uses this date to cap maximum flashcard intervals."
                />
              </div>
              <div className="text-2xl sm:text-3xl font-bold text-teal-700 dark:text-teal-400 mt-1">
                {stats.days_left !== null ? `${stats.days_left}d` : '—'}
              </div>
              <div className="text-xs text-stone-500 dark:text-stone-400 mt-1">
                {stats.exam_date ? `Target ${formatDateShort(stats.exam_date)}` : 'Set a study plan'}
              </div>
            </div>

            {/* Study Streak */}
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-4 shadow-sm">
              <div className="text-xs font-semibold uppercase tracking-wide text-stone-500 dark:text-stone-400 inline-flex items-center gap-1.5">
                <span>Study Streak</span>
                <InfoTip
                  title="Study Streak"
                  text="Consecutive days (Asia/Kolkata timezone) where you reviewed at least one flashcard, completed a study task, or logged study minutes."
                />
              </div>
              <div className="text-2xl sm:text-3xl font-bold text-amber-600 dark:text-amber-400 mt-1">
                {stats.streak_days} {stats.streak_days === 1 ? 'day' : 'days'}
              </div>
              <div className="text-xs text-stone-500 dark:text-stone-400 mt-1">
                {stats.cards.reviews_today} reviews today
              </div>
            </div>

            {/* Today's Plan Progress */}
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-4 shadow-sm">
              <div className="flex items-center justify-between gap-1">
                <span className="text-xs font-semibold uppercase tracking-wide text-stone-500 dark:text-stone-400">
                  Today&apos;s Plan
                </span>
                {stats.today_plan && <PhaseBadge phase={stats.today_plan.phase} />}
              </div>
              {stats.today_plan ? (
                <>
                  <div className="text-2xl sm:text-3xl font-bold text-stone-900 dark:text-stone-100 mt-1">
                    {stats.today_plan.tasks_completed}/{stats.today_plan.tasks_total}
                  </div>
                  <div className="text-xs text-stone-500 dark:text-stone-400 mt-1">
                    {formatMinutes(stats.today_plan.actual_minutes_logged)} /{' '}
                    {formatMinutes(stats.today_plan.planned_minutes)}
                  </div>
                </>
              ) : (
                <div className="mt-2">
                  <Link
                    to="/"
                    className="text-xs font-semibold text-teal-700 dark:text-teal-400 hover:underline"
                  >
                    Create study plan →
                  </Link>
                </div>
              )}
            </div>

            {/* Card Inventory */}
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-4 shadow-sm">
              <div className="text-xs font-semibold uppercase tracking-wide text-stone-500 dark:text-stone-400 inline-flex items-center gap-1.5">
                <span>Card Inventory</span>
                <InfoTip
                  title="Card Inventory"
                  align="right"
                  text="Due = previously studied cards ready for review now; New = unseen cards; Leeches = cards lapsed 4+ times."
                />
              </div>
              <div className="text-2xl sm:text-3xl font-bold text-stone-900 dark:text-stone-100 mt-1">
                {stats.cards.due_now} <span className="text-sm font-normal text-stone-400">due</span>
              </div>
              <div className="text-xs text-stone-500 dark:text-stone-400 mt-1">
                {stats.cards.new_available} new · {stats.cards.total_published} published ·{' '}
                <span className={stats.cards.leeches > 0 ? 'text-rose-600 dark:text-rose-400 font-semibold' : ''}>
                  {stats.cards.leeches} leeches
                </span>
              </div>
            </div>
          </div>

          {/* Paper Coverage + 14-day Review Chart */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
            <section className="lg:col-span-5 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 space-y-4 shadow-sm">
              <h2 className="text-base font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
                <span>Paper-wise Coverage</span>
                <InfoTip
                  title="Paper-wise Coverage"
                  align="left"
                  text="Shows completed topic study minutes vs total planned topic minutes in your active study plan (or share of reviewed topics when no plan is active)."
                />
              </h2>
              {stats.paper_coverage.length === 0 ? (
                <p className="text-sm text-stone-500">No papers configured.</p>
              ) : (
                <div className="space-y-3.5">
                  {stats.paper_coverage.map((pc) => (
                    <div key={pc.paper_code} className="space-y-1.5">
                      <div className="flex items-center justify-between gap-2 text-xs">
                        <span className="font-semibold text-stone-800 dark:text-stone-200 truncate">
                          {formatPaperCode(pc.paper_code)}: {pc.title}
                        </span>
                        <span className="shrink-0 font-mono font-bold text-teal-700 dark:text-teal-400">
                          {pc.coverage_pct.toFixed(1)}%
                        </span>
                      </div>
                      <div className="h-2.5 rounded-full bg-stone-200 dark:bg-stone-800 overflow-hidden">
                        <div
                          className="h-full rounded-full bg-teal-600 dark:bg-teal-400 transition-all duration-300"
                          style={{ width: `${Math.min(100, pc.coverage_pct)}%` }}
                        />
                      </div>
                      {pc.planned_minutes > 0 && (
                        <div className="text-[11px] text-stone-400">
                          {formatMinutes(pc.completed_minutes)} / {formatMinutes(pc.planned_minutes)}{' '}
                          planned
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </section>

            <section className="lg:col-span-7 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 space-y-3 shadow-sm">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-bold text-stone-900 dark:text-stone-100">
                  14-Day Review Activity
                </h2>
                <span className="text-xs text-stone-500 dark:text-stone-400">
                  Total: {stats.reviews_14d.reduce((acc, r) => acc + r.count, 0)} reviews
                </span>
              </div>
              <SimpleBarChart
                data={stats.reviews_14d.map((r) => ({
                  label: r.date.slice(5),
                  value: r.count,
                  tooltip: `${formatDateShort(r.date)}: ${r.count} review(s)`,
                }))}
                emptyText="Start reviewing flashcards to build your 14-day chart."
              />
            </section>
          </div>

          {/* Negative-Marking Confidence Accuracy Table */}
          <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 space-y-4 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
                  <span>Negative-Marking Confidence Calibration (−{stats.confidence.negative_marking})</span>
                  <InfoTip
                    title="Confidence Calibration"
                    align="left"
                    text="Evaluates your MCQ flashcard accuracy per confidence tag. Once you log ≥5 '50-50' attempts, the verdict tells you whether your 50-50 guesses are adding or losing net marks."
                  />
                </h2>
                <p className="text-xs text-stone-500 dark:text-stone-400">
                  Tracks your real expected value across Sure, 50-50, Guess, and Skip MCQ attempts.
                </p>
              </div>

              {/* Prominent 50-50 EV Verdict Badge */}
              <span
                className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-bold border ${
                  stats.confidence.fifty_fifty_verdict === 'positive'
                    ? 'bg-emerald-50 text-emerald-800 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800'
                    : stats.confidence.fifty_fifty_verdict === 'negative'
                      ? 'bg-rose-50 text-rose-800 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800'
                      : 'bg-stone-100 text-stone-600 border-stone-200 dark:bg-stone-800 dark:text-stone-300 dark:border-stone-700'
                }`}
              >
                {stats.confidence.fifty_fifty_verdict === 'positive'
                  ? '50-50 Verdict: +EV (Keep attempting 50-50s)'
                  : stats.confidence.fifty_fifty_verdict === 'negative'
                    ? '50-50 Verdict: −EV (Skip borderline 50-50s)'
                    : '50-50 Verdict: Need ≥5 attempts'}
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-sm border-collapse">
                <thead>
                  <tr className="border-b border-stone-200 dark:border-stone-800 text-xs uppercase text-stone-500 dark:text-stone-400">
                    <th className="text-left py-2 px-3">Confidence</th>
                    <th className="text-right py-2 px-3">Attempts</th>
                    <th className="text-right py-2 px-3">Correct</th>
                    <th className="text-right py-2 px-3">Wrong</th>
                    <th className="text-right py-2 px-3">Accuracy</th>
                    <th className="text-right py-2 px-3">Net Marks</th>
                    <th className="text-right py-2 px-3">Net / Attempt</th>
                  </tr>
                </thead>
                <tbody>
                  {stats.confidence.buckets.map((b) => (
                    <tr
                      key={b.confidence}
                      className={`border-b border-stone-100 dark:border-stone-800/70 ${
                        b.confidence === 'fifty_fifty'
                          ? 'bg-amber-50/50 dark:bg-amber-950/20 font-medium'
                          : ''
                      }`}
                    >
                      <td className="py-2.5 px-3 font-semibold text-stone-900 dark:text-stone-100">
                        {CONFIDENCE_LABELS[b.confidence]}
                      </td>
                      <td className="py-2.5 px-3 text-right font-mono">{b.attempts}</td>
                      <td className="py-2.5 px-3 text-right font-mono text-emerald-700 dark:text-emerald-400">
                        {b.correct}
                      </td>
                      <td className="py-2.5 px-3 text-right font-mono text-rose-600 dark:text-rose-400">
                        {b.wrong}
                      </td>
                      <td className="py-2.5 px-3 text-right font-mono">
                        {b.confidence === 'skip' ? '—' : `${b.accuracy_pct.toFixed(1)}%`}
                      </td>
                      <td
                        className={`py-2.5 px-3 text-right font-mono font-semibold ${
                          b.net > 0
                            ? 'text-emerald-700 dark:text-emerald-400'
                            : b.net < 0
                              ? 'text-rose-600 dark:text-rose-400'
                              : 'text-stone-500'
                        }`}
                      >
                        {b.net > 0 ? `+${b.net.toFixed(2)}` : b.net.toFixed(2)}
                      </td>
                      <td className="py-2.5 px-3 text-right font-mono">
                        {b.confidence === 'skip'
                          ? '0.000'
                          : b.net_per_attempt > 0
                            ? `+${b.net_per_attempt.toFixed(3)}`
                            : b.net_per_attempt.toFixed(3)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          {/* Recent Mocks & Leech Alert Card */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 space-y-3 shadow-sm">
              <div className="flex items-center justify-between">
                <h2 className="text-base font-bold text-stone-900 dark:text-stone-100">
                  Recent Mocks
                </h2>
                <Link
                  to="/pyqs/mock"
                  className="text-xs font-semibold text-teal-700 dark:text-teal-400 hover:underline"
                >
                  Take Mock →
                </Link>
              </div>
              {stats.recent_mocks.length === 0 ? (
                <p className="text-sm text-stone-500 dark:text-stone-400 py-4">
                  No mocks completed yet.
                </p>
              ) : (
                <div className="divide-y divide-stone-100 dark:divide-stone-800">
                  {stats.recent_mocks.map((m) => (
                    <div
                      key={m.id}
                      className="py-2.5 flex items-center justify-between gap-2 text-sm"
                    >
                      <div className="min-w-0">
                        <div className="font-semibold text-stone-900 dark:text-stone-100 truncate">
                          {m.mode.replace('_', ' ').toUpperCase()}
                          {m.paper_code ? ` · ${formatPaperCode(m.paper_code)}` : ''}
                          {m.year ? ` (${m.year})` : ''}
                        </div>
                        <div className="text-xs text-stone-500 dark:text-stone-400">
                          {formatDateTimeShort(m.created_at)} · {m.correct}R/{m.wrong}W/{m.skipped}S
                        </div>
                      </div>
                      <div className="font-mono font-bold text-teal-700 dark:text-teal-400 shrink-0">
                        {m.net_score.toFixed(2)} / {m.total_questions}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </section>

            {/* Leech Alert Card */}
            <section className="rounded-2xl bg-white dark:bg-stone-900 border border-rose-200/80 dark:border-rose-900/60 p-5 space-y-3 shadow-sm">
              <div className="flex items-center justify-between gap-2">
                <div>
                  <h2 className="text-base font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
                    <span>Leech Alerts ({stats.cards.leeches})</span>
                    <InfoTip
                      title="Leech Alerts"
                      align="left"
                      text="Cards automatically flagged after 4+ lapses ('Again'). Tap 'Study Leeches' to drill them in isolation and add memory hooks."
                    />
                  </h2>
                  <p className="text-xs text-stone-500 dark:text-stone-400">
                    Cards lapsed ≥ 4 times — need mnemonics or focused drills.
                  </p>
                </div>
                <Link
                  to="/cards?leech=1"
                  className="shrink-0 min-h-[38px] inline-flex items-center px-3.5 rounded-xl text-xs font-semibold bg-rose-600 hover:bg-rose-700 text-white"
                >
                  Study Leeches
                </Link>
              </div>

              {stats.top_leeches.length === 0 ? (
                <p className="text-sm text-emerald-700 dark:text-emerald-400 py-3">
                  No leech cards right now — great retention!
                </p>
              ) : (
                <ul className="space-y-2">
                  {stats.top_leeches.map((l) => (
                    <li
                      key={l.id}
                      className="rounded-xl bg-rose-50/50 dark:bg-rose-950/30 border border-rose-100 dark:border-rose-900/50 p-3 flex items-start justify-between gap-3"
                    >
                      <div className="min-w-0">
                        <p className="text-xs sm:text-sm font-medium text-stone-800 dark:text-stone-200 line-clamp-2">
                          {l.front}
                        </p>
                        {l.topic_title && (
                          <span className="text-[11px] text-stone-500 dark:text-stone-400">
                            {l.topic_title}
                          </span>
                        )}
                      </div>
                      <span className="shrink-0 px-2 py-0.5 rounded-full text-xs font-bold bg-rose-100 dark:bg-rose-900 text-rose-700 dark:text-rose-200">
                        {l.lapses}×
                      </span>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </div>
        </>
      )}

      {/* Quick Settings Row */}
      <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-4">
            <label className="flex items-center gap-2 text-xs font-semibold text-stone-600 dark:text-stone-300">
              <span>Category:</span>
              <select
                value={category}
                onChange={(e) => handleCategoryChange(e.target.value as CategoryCode)}
                className="min-h-[38px] px-2.5 rounded-lg border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs font-semibold text-stone-800 dark:text-stone-100"
              >
                {CATEGORIES.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </label>

            <ThemeToggle showLabel />
          </div>

          <div className="flex items-center gap-2.5">
            {role === 'admin' && (
              <Link
                to="/admin"
                className="min-h-[40px] inline-flex items-center px-4 rounded-xl text-xs font-semibold bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300 border border-teal-200 dark:border-teal-800 hover:bg-teal-100"
              >
                Admin Console
              </Link>
            )}
            <button
              type="button"
              onClick={() => {
                void handleLogout();
              }}
              className="min-h-[40px] px-4 rounded-xl text-xs font-semibold border border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-300 hover:bg-rose-50 dark:hover:bg-rose-950/40"
            >
              Log Out
            </button>
          </div>
        </div>
      </section>
    </div>
  );
}
