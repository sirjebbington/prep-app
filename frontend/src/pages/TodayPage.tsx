import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, isNetworkError } from '../api/client';
import type {
  PlanCreateIn,
  PlanCreateOut,
  PlanDayOut,
  PlanDayPatchIn,
  PlanRebalanceOut,
  PlanTask,
  TodayPlanOut,
} from '../api/types';
import { InfoTip } from '../components/InfoTip';
import { Modal } from '../components/Modal';
import { PhaseBadge } from '../components/PhaseBadge';
import { ProgressRing } from '../components/ProgressRing';
import { useActiveExam } from '../context/ExamContext';
import {
  addDaysLocal,
  formatDateShort,
  formatDurationSec,
  formatMinutes,
  formatPaperCode,
  toLocalIsoDate,
} from '../lib/format';
import { kvGet, kvSet } from '../offline/db';
import { enqueue } from '../offline/sync';

const WEEKDAYS = [
  { value: '', label: 'None (study every day)' },
  { value: '0', label: 'Monday' },
  { value: '1', label: 'Tuesday' },
  { value: '2', label: 'Wednesday' },
  { value: '3', label: 'Thursday' },
  { value: '4', label: 'Friday' },
  { value: '5', label: 'Saturday' },
  { value: '6', label: 'Sunday' },
];

function taskActionMeta(task: PlanTask): { to: string; label: string } {
  if (task.link) {
    if (task.type === 'srs_review') return { to: task.link, label: 'Start Due Cards' };
    if (task.type === 'current_affairs') return { to: task.link, label: 'CA Cards' };
    if (task.type === 'pyq_drill') return { to: task.link, label: 'Practice PYQs' };
    if (task.type === 'full_mock') return { to: task.link, label: 'Start Mock' };
    return { to: task.link, label: 'Open Guide' };
  }
  if (task.type === 'srs_review') return { to: '/cards?mode=due', label: 'Start Due Cards' };
  if (task.type === 'current_affairs') {
    return { to: '/cards?mode=due&ca_months=3', label: 'CA Cards' };
  }
  if (task.type === 'pyq_drill') {
    return {
      to: task.topic_id ? `/pyqs?topic=${encodeURIComponent(task.topic_id)}` : '/pyqs',
      label: 'Practice PYQs',
    };
  }
  if (task.type === 'full_mock') {
    return {
      to: task.paper_code
        ? `/pyqs/mock?paper=${encodeURIComponent(task.paper_code)}`
        : '/pyqs/mock',
      label: 'Start Mock',
    };
  }
  return {
    to: task.topic_id ? `/guide#${task.topic_id}` : '/guide',
    label: 'Open Guide',
  };
}

function statusPillClass(status: string): string {
  switch (status) {
    case 'done':
      return 'bg-emerald-50 text-emerald-800 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800';
    case 'partial':
      return 'bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800';
    case 'missed':
      return 'bg-rose-50 text-rose-800 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800';
    default:
      return 'bg-stone-100 text-stone-600 border-stone-200 dark:bg-stone-800 dark:text-stone-300 dark:border-stone-700';
  }
}

export function TodayPage() {
  const { exam } = useActiveExam();

  const [todayData, setTodayData] = useState<TodayPlanOut | null>(null);
  const [upcomingDays, setUpcomingDays] = useState<PlanDayOut[]>([]);
  const [loading, setLoading] = useState(true);
  const [offlineMode, setOfflineMode] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  // Plan Creation form state
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [startDate, setStartDate] = useState(() => toLocalIsoDate(new Date()));
  const [endDate, setEndDate] = useState(() => toLocalIsoDate(addDaysLocal(new Date(), 90)));
  const [weekdayHours, setWeekdayHours] = useState(3);
  const [weekendHours, setWeekendHours] = useState(6);
  const [restDay, setRestDay] = useState<string>('');
  const [showWeights, setShowWeights] = useState(false);
  const [focusWeights, setFocusWeights] = useState<Record<string, number>>({
    paper_1: 1.0,
    paper_2: 1.0,
    paper_3: 1.0,
    paper_4: 0.6,
  });
  const [creatingPlan, setCreatingPlan] = useState(false);

  // Stopwatch & Manual logging
  const [timerRunning, setTimerRunning] = useState(false);
  const [elapsedSec, setElapsedSec] = useState(0);
  const [manualMinutes, setManualMinutes] = useState('');

  // Debounced notes state
  const [notesDraft, setNotesDraft] = useState('');
  const [notesSaving, setNotesSaving] = useState<'idle' | 'saving' | 'saved'>('idle');
  const notesDebounceRef = useRef<number | null>(null);

  // Rebalance modal
  const [rebalanceOpen, setRebalanceOpen] = useState(false);
  const [rebalancing, setRebalancing] = useState(false);

  // Upcoming days expandable state
  const [expandedDayId, setExpandedDayId] = useState<number | null>(null);

  // Sync default focus weights from exam config when available
  useEffect(() => {
    const fw = exam?.config?.planner_defaults?.focus_weights;
    if (fw && Object.keys(fw).length > 0) {
      setFocusWeights({ ...fw });
    }
  }, [exam]);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    setOfflineMode(false);
    try {
      const data = await api<TodayPlanOut>('/plans/today');
      setTodayData(data);
      setNotesDraft(data.day?.notes ?? '');
      void kvSet('todayPlan', data);

      if (data.plan) {
        const now = new Date();
        const start = toLocalIsoDate(now);
        const end = toLocalIsoDate(addDaysLocal(now, 13));
        try {
          const days = await api<PlanDayOut[]>(
            `/plans/active/days?start=${encodeURIComponent(start)}&end=${encodeURIComponent(end)}`
          );
          setUpcomingDays(days);
        } catch {
          setUpcomingDays(data.day ? [data.day] : []);
        }
      } else {
        setUpcomingDays([]);
      }
    } catch (err) {
      if (isNetworkError(err)) {
        const cached = await kvGet<TodayPlanOut>('todayPlan');
        if (cached) {
          setTodayData(cached);
          setNotesDraft(cached.day?.notes ?? '');
          setUpcomingDays(cached.day ? [cached.day] : []);
          setOfflineMode(true);
        } else {
          setError('Offline and no cached study plan available yet.');
        }
      } else {
        setError(err instanceof Error ? err.message : 'Failed to load study plan');
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  // Stopwatch ticker
  useEffect(() => {
    if (!timerRunning) return;
    const id = window.setInterval(() => {
      setElapsedSec((prev) => prev + 1);
    }, 1000);
    return () => window.clearInterval(id);
  }, [timerRunning]);

  // Cleanup debounce timer on unmount
  useEffect(() => {
    return () => {
      if (notesDebounceRef.current !== null) {
        window.clearTimeout(notesDebounceRef.current);
      }
    };
  }, []);

  const persistDayPatch = useCallback(
    async (dayId: number, patch: PlanDayPatchIn, optimisticUpdater: (prev: PlanDayOut) => PlanDayOut) => {
      setTodayData((prev) => {
        if (!prev || !prev.day) return prev;
        const updatedDay = optimisticUpdater(prev.day);
        const next: TodayPlanOut = { ...prev, day: updatedDay };
        void kvSet('todayPlan', next);
        return next;
      });
      setUpcomingDays((prev) =>
        prev.map((d) => (d.id === dayId ? optimisticUpdater(d) : d))
      );

      if (!navigator.onLine) {
        await enqueue('plan_patch', { dayId, patch });
        return;
      }

      try {
        const serverDay = await api<PlanDayOut>(`/plans/days/${dayId}`, {
          method: 'PATCH',
          body: patch,
        });
        setTodayData((prev) => {
          if (!prev) return prev;
          const next = { ...prev, day: serverDay };
          void kvSet('todayPlan', next);
          return next;
        });
        setUpcomingDays((prev) => prev.map((d) => (d.id === serverDay.id ? serverDay : d)));
      } catch (err) {
        if (isNetworkError(err)) {
          await enqueue('plan_patch', { dayId, patch });
        }
      }
    },
    []
  );

  const handleToggleTask = (taskId: string) => {
    const day = todayData?.day;
    if (!day) return;
    const exists = day.completed_task_ids.includes(taskId);
    const nextIds = exists
      ? day.completed_task_ids.filter((id) => id !== taskId)
      : [...day.completed_task_ids, taskId];

    void persistDayPatch(day.id, { completed_task_ids: nextIds }, (d) => ({
      ...d,
      completed_task_ids: nextIds,
      status:
        d.tasks.length > 0 && nextIds.length >= d.tasks.length
          ? 'done'
          : nextIds.length > 0 || d.actual_minutes_logged > 0
            ? 'partial'
            : 'pending',
    }));
  };

  const handleLogMinutes = (addedMinutes: number) => {
    const day = todayData?.day;
    if (!day || addedMinutes <= 0) return;
    const nextTotal = Math.min(1440, day.actual_minutes_logged + addedMinutes);
    void persistDayPatch(day.id, { actual_minutes_logged: nextTotal }, (d) => ({
      ...d,
      actual_minutes_logged: nextTotal,
      status: d.status === 'pending' ? 'partial' : d.status,
    }));
  };

  const handleLogStopwatch = () => {
    if (elapsedSec <= 0) return;
    const mins = Math.max(1, Math.round(elapsedSec / 60));
    setTimerRunning(false);
    setElapsedSec(0);
    handleLogMinutes(mins);
    setNotice(`Logged ${mins} min to today's study time.`);
  };

  const handleManualLogSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const parsed = parseInt(manualMinutes, 10);
    if (Number.isNaN(parsed) || parsed <= 0) return;
    handleLogMinutes(parsed);
    setManualMinutes('');
    setNotice(`Added ${parsed} min to today's study log.`);
  };

  const handleNotesChange = (value: string) => {
    setNotesDraft(value);
    const day = todayData?.day;
    if (!day) return;

    setNotesSaving('saving');
    if (notesDebounceRef.current !== null) {
      window.clearTimeout(notesDebounceRef.current);
    }
    notesDebounceRef.current = window.setTimeout(() => {
      void persistDayPatch(day.id, { notes: value }, (d) => ({ ...d, notes: value })).then(() => {
        setNotesSaving('saved');
      });
    }, 700);
  };

  const handleCreatePlan = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreatingPlan(true);
    setError(null);
    setNotice(null);
    try {
      const payload: PlanCreateIn = {
        start_date: startDate,
        end_date: endDate,
        weekday_hours: Number(weekdayHours),
        weekend_hours: Number(weekendHours),
        rest_day: restDay === '' ? null : Number(restDay),
        focus_weights: focusWeights,
      };
      const res = await api<PlanCreateOut>('/plans', {
        method: 'POST',
        body: payload,
      });
      setShowCreateForm(false);
      setNotice(`Study plan created across ${res.days_count} days!`);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create study plan');
    } finally {
      setCreatingPlan(false);
    }
  };

  const handleRebalance = async () => {
    setRebalancing(true);
    setError(null);
    try {
      const res = await api<PlanRebalanceOut>('/plans/active/rebalance', { method: 'POST' });
      setRebalanceOpen(false);
      setNotice(
        `Plan rebalanced: preserved ${res.preserved_days} day(s), rebuilt ${res.rebuilt_days} day(s)${
          res.compressed ? ' (compressed to fit remaining dates)' : ''
        }.`
      );
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to rebalance study plan');
    } finally {
      setRebalancing(false);
    }
  };

  const paperWeightEntries = useMemo(() => {
    const papers = exam?.config?.papers ?? [];
    if (papers.length > 0) {
      return papers.map((p) => ({
        code: p.code,
        title: `${formatPaperCode(p.code)}: ${p.title}`,
        value: focusWeights[p.code] ?? 1.0,
      }));
    }
    return Object.entries(focusWeights).map(([code, value]) => ({
      code,
      title: formatPaperCode(code),
      value,
    }));
  }, [exam, focusWeights]);

  const day = todayData?.day ?? null;
  const plan = todayData?.plan ?? null;
  const totalTasks = day?.tasks.length ?? 0;
  const doneTasks = day
    ? day.tasks.filter((t) => day.completed_task_ids.includes(t.id)).length
    : 0;
  const completionPct = totalTasks > 0 ? (doneTasks / totalTasks) * 100 : 0;

  if (loading) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-24 rounded-2xl bg-white/80 dark:bg-stone-900 border border-stone-200 dark:border-stone-800" />
        <div className="grid grid-cols-1 md:grid-cols-12 gap-5">
          <div className="md:col-span-7 h-72 rounded-2xl bg-white/80 dark:bg-stone-900 border border-stone-200 dark:border-stone-800" />
          <div className="md:col-span-5 h-72 rounded-2xl bg-white/80 dark:bg-stone-900 border border-stone-200 dark:border-stone-800" />
        </div>
      </div>
    );
  }

  // Show Plan Creation form if no active plan or user toggled New Plan
  if (!plan || showCreateForm) {
    return (
      <div className="max-w-2xl mx-auto space-y-5">
        <div className="flex items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-stone-900 dark:text-stone-50">
              {plan ? 'Create a New Study Plan' : 'Build Your Study Plan'}
            </h1>
            <p className="text-sm text-stone-500 dark:text-stone-400 mt-1">
              Auto-schedules foundation, practice, mocks, and revision buffer for{' '}
              {exam?.name ?? 'your active exam'}.
            </p>
          </div>
          {plan && (
            <button
              type="button"
              onClick={() => setShowCreateForm(false)}
              className="min-h-[40px] px-3.5 rounded-xl border border-stone-200 dark:border-stone-700 text-sm font-medium text-stone-700 dark:text-stone-200 hover:bg-stone-100 dark:hover:bg-stone-800"
            >
              Cancel
            </button>
          )}
        </div>

        {error && (
          <div className="rounded-xl p-4 bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-800 text-sm text-rose-800 dark:text-rose-200">
            {error}
          </div>
        )}

        <form
          onSubmit={(e) => {
            void handleCreatePlan(e);
          }}
          className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 shadow-sm p-5 sm:p-6 space-y-5"
        >
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <label className="block space-y-1.5">
              <span className="text-xs font-semibold uppercase tracking-wide text-stone-600 dark:text-stone-400">
                Start Date
              </span>
              <input
                type="date"
                required
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                className="w-full min-h-[44px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
              />
            </label>

            <label className="block space-y-1.5">
              <span className="text-xs font-semibold uppercase tracking-wide text-stone-600 dark:text-stone-400 inline-flex items-center gap-1.5">
                <span>Target / Exam Date</span>
                <InfoTip
                  title="Target / Exam Date"
                  align="right"
                  text="Splits your timeline into Foundation (~55%), Practice (~23%), and Revision (~22%) phases, and caps FSRS flashcard intervals so cards are never scheduled past exam day."
                />
              </span>
              <input
                type="date"
                required
                min={startDate}
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                className="w-full min-h-[44px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
              />
            </label>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <label className="block space-y-1.5">
              <span className="text-xs font-semibold uppercase tracking-wide text-stone-600 dark:text-stone-400 inline-flex items-center gap-1.5">
                <span>Weekday Study Hours ({weekdayHours}h)</span>
                <InfoTip
                  title="Daily Study Budget"
                  align="left"
                  text="About 25% of each study day is automatically reserved for FSRS due reviews and daily Current Affairs; the remaining time is distributed across syllabus topics."
                />
              </span>
              <input
                type="number"
                min={0.5}
                max={16}
                step={0.5}
                required
                value={weekdayHours}
                onChange={(e) => setWeekdayHours(Number(e.target.value))}
                className="w-full min-h-[44px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
              />
            </label>

            <label className="block space-y-1.5">
              <span className="text-xs font-semibold uppercase tracking-wide text-stone-600 dark:text-stone-400">
                Weekend Study Hours ({weekendHours}h)
              </span>
              <input
                type="number"
                min={0.5}
                max={16}
                step={0.5}
                required
                value={weekendHours}
                onChange={(e) => setWeekendHours(Number(e.target.value))}
                className="w-full min-h-[44px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
              />
            </label>
          </div>

          <label className="block space-y-1.5">
            <span className="text-xs font-semibold uppercase tracking-wide text-stone-600 dark:text-stone-400 inline-flex items-center gap-1.5">
              <span>Weekly Rest Day</span>
              <InfoTip
                title="Weekly Rest Day"
                align="left"
                text="Schedules 0 study minutes on your chosen weekday so your plan stays sustainable without falling behind."
              />
            </span>
            <select
              value={restDay}
              onChange={(e) => setRestDay(e.target.value)}
              className="w-full min-h-[44px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
            >
              {WEEKDAYS.map((w) => (
                <option key={w.value} value={w.value}>
                  {w.label}
                </option>
              ))}
            </select>
          </label>

          {/* Collapsible Paper Focus Weights */}
          <div className="rounded-xl border border-stone-200 dark:border-stone-800">
            <div className="w-full flex items-center justify-between px-4 py-3 text-sm font-semibold text-stone-700 dark:text-stone-200 bg-cream-50/70 dark:bg-stone-800/60 hover:bg-cream-100 dark:hover:bg-stone-800 transition-colors rounded-xl">
              <div className="inline-flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => setShowWeights((s) => !s)}
                  className="text-left focus:outline-none"
                >
                  Customize Paper Focus Weights
                </button>
                <InfoTip
                  title="Paper Focus Weights"
                  align="left"
                  text="Adjust time allocation multipliers per paper (0.2×–2.0×). Every written paper (I, II, III) keeps at least a 20% floor to protect OPSC ASO sectional cutoffs."
                />
              </div>
              <button
                type="button"
                onClick={() => setShowWeights((s) => !s)}
                className="text-xs text-stone-500 px-2 py-1 rounded hover:bg-stone-200/60 dark:hover:bg-stone-700"
              >
                {showWeights ? 'Hide' : 'Show'}
              </button>
            </div>

            {showWeights && (
              <div className="p-4 space-y-3.5 bg-white dark:bg-stone-900 border-t border-stone-200 dark:border-stone-800">
                <p className="text-xs text-stone-500 dark:text-stone-400">
                  Increase weight for weaker papers. Written papers are protected with a minimum
                  share so none are neglected.
                </p>
                {paperWeightEntries.map((item) => (
                  <div key={item.code} className="space-y-1">
                    <div className="flex items-center justify-between text-xs font-medium">
                      <span className="text-stone-700 dark:text-stone-200 truncate pr-2">
                        {item.title}
                      </span>
                      <span className="font-mono text-teal-700 dark:text-teal-400">
                        {item.value.toFixed(1)}×
                      </span>
                    </div>
                    <input
                      type="range"
                      min={0.2}
                      max={2.0}
                      step={0.1}
                      value={item.value}
                      onChange={(e) =>
                        setFocusWeights((prev) => ({
                          ...prev,
                          [item.code]: Number(e.target.value),
                        }))
                      }
                      className="w-full accent-teal-700"
                    />
                  </div>
                ))}
              </div>
            )}
          </div>

          <button
            type="submit"
            disabled={creatingPlan}
            className="w-full min-h-[48px] rounded-xl font-semibold text-base bg-teal-700 hover:bg-teal-800 text-white shadow-sm transition-colors disabled:opacity-50"
          >
            {creatingPlan ? 'Generating Schedule…' : 'Generate Study Plan'}
          </button>
        </form>
      </div>
    );
  }

  return (
    <div className="space-y-5">
      {/* Top Hero Banner */}
      <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 shadow-sm p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400">
              {formatDateShort(day?.plan_date ?? toLocalIsoDate(new Date()))}
            </span>
            {day && (
              <span className="inline-flex items-center gap-1">
                <PhaseBadge phase={day.phase} />
                <InfoTip
                  title="Study Phase"
                  align="left"
                  text="Foundation builds core syllabus topics; Practice adds daily PYQ drills and Sunday full mocks; Revision focuses on alternate-day full mocks and rapid 30-min revision blocks."
                />
              </span>
            )}
            {todayData?.days_left !== null && todayData?.days_left !== undefined && (
              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-100/90 dark:bg-amber-950/70 text-amber-900 dark:text-amber-200 border border-amber-200 dark:border-amber-800">
                {todayData.days_left > 0
                  ? `${todayData.days_left} days to target`
                  : todayData.days_left === 0
                    ? 'Target Day!'
                    : `${Math.abs(todayData.days_left)}d past target`}
              </span>
            )}
          </div>
          <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-stone-900 dark:text-stone-50">
            Today&apos;s Focus
          </h1>
          <p className="text-xs sm:text-sm text-stone-500 dark:text-stone-400">
            Plan window: {formatDateShort(plan.start_date)} – {formatDateShort(plan.end_date)} ·{' '}
            {day ? `${formatMinutes(day.actual_minutes_logged)} / ${formatMinutes(day.planned_minutes)} logged` : 'No tasks scheduled today'}
          </p>
        </div>

        <div className="flex items-center justify-between sm:justify-end gap-4">
          <ProgressRing
            percent={completionPct}
            size={72}
            strokeWidth={6}
            label={`${Math.round(completionPct)}%`}
            sublabel={`${doneTasks}/${totalTasks}`}
          />
          <div className="flex flex-col gap-2">
            <div className="inline-flex items-center gap-1.5">
              <button
                type="button"
                onClick={() => setRebalanceOpen(true)}
                className="min-h-[40px] px-3.5 py-2 rounded-xl text-xs font-semibold bg-amber-50 hover:bg-amber-100 text-amber-900 border border-amber-200 dark:bg-amber-950/50 dark:hover:bg-amber-950 dark:text-amber-200 dark:border-amber-800 transition-colors"
              >
                Rebalance Plan
              </button>
              <InfoTip
                title="One-Click Rebalance"
                align="right"
                text="Redistributes only your uncompleted topics across remaining days up to your exam date without modifying or deleting past completed logs."
              />
            </div>
            <button
              type="button"
              onClick={() => setShowCreateForm(true)}
              className="min-h-[36px] px-3 py-1.5 rounded-xl text-xs font-medium text-stone-600 dark:text-stone-300 border border-stone-200 dark:border-stone-700 hover:bg-stone-100 dark:hover:bg-stone-800 transition-colors"
            >
              New Plan
            </button>
          </div>
        </div>
      </div>

      {offlineMode && (
        <div className="rounded-xl px-4 py-3 text-xs sm:text-sm bg-amber-50 dark:bg-amber-950/50 border border-amber-200 dark:border-amber-800 text-amber-900 dark:text-amber-200">
          Showing cached offline plan. Checked tasks, timer logs, and notes will sync automatically
          when you reconnect.
        </div>
      )}

      {notice && (
        <div className="rounded-xl px-4 py-3 text-sm bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200 dark:border-emerald-800 text-emerald-900 dark:text-emerald-200 flex items-center justify-between gap-2">
          <span>{notice}</span>
          <button
            type="button"
            onClick={() => setNotice(null)}
            className="text-xs font-semibold underline"
          >
            Dismiss
          </button>
        </div>
      )}

      {error && (
        <div className="rounded-xl px-4 py-3 text-sm bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-800 text-rose-800 dark:text-rose-200">
          {error}
        </div>
      )}

      {/* Main 2-column layout on md+ */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-5 items-start">
        {/* Left column: Today's Tasks, Timer, Notes */}
        <div className="md:col-span-7 space-y-5">
          {/* Task Checklist Card */}
          <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 shadow-sm p-5 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
                <span>Time-Boxed Checklist</span>
                <InfoTip
                  title="Daily Time-Boxed Tasks"
                  align="left"
                  text="Check off blocks as you finish them. Use the jump-links on the right to launch due flashcards, topic PYQs, timed mocks, or the exact syllabus topic."
                />
              </h2>
              {day && (
                <span className="text-xs font-medium text-stone-500 dark:text-stone-400">
                  {formatMinutes(day.planned_minutes)} planned
                </span>
              )}
            </div>

            {!day || day.tasks.length === 0 ? (
              <div className="rounded-xl bg-cream-100 dark:bg-stone-800/60 p-5 text-center space-y-3">
                <p className="text-sm font-medium text-stone-700 dark:text-stone-200">
                  {day?.planned_minutes === 0
                    ? 'Scheduled Rest Day — recharge and keep streaks light!'
                    : 'No tasks scheduled for today in your active plan window.'}
                </p>
                <div className="flex flex-wrap items-center justify-center gap-2">
                  <Link
                    to="/cards?mode=due"
                    className="inline-flex items-center min-h-[40px] px-4 rounded-xl text-xs font-semibold bg-teal-700 hover:bg-teal-800 text-white"
                  >
                    Start Due Cards
                  </Link>
                  <Link
                    to="/pyqs"
                    className="inline-flex items-center min-h-[40px] px-4 rounded-xl text-xs font-semibold border border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-900 text-stone-700 dark:text-stone-200"
                  >
                    Practice PYQs
                  </Link>
                  <Link
                    to="/guide"
                    className="inline-flex items-center min-h-[40px] px-4 rounded-xl text-xs font-semibold border border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-900 text-stone-700 dark:text-stone-200"
                  >
                    Open Guide
                  </Link>
                </div>
              </div>
            ) : (
              <ul className="space-y-2.5">
                {day.tasks.map((task) => {
                  const checked = day.completed_task_ids.includes(task.id);
                  const action = taskActionMeta(task);
                  return (
                    <li
                      key={task.id}
                      className={`rounded-xl border p-3.5 flex items-start gap-3 transition-colors ${
                        checked
                          ? 'bg-emerald-50/40 dark:bg-emerald-950/20 border-emerald-200/80 dark:border-emerald-900/60'
                          : 'bg-cream-50/60 dark:bg-stone-800/40 border-stone-200/80 dark:border-stone-800'
                      }`}
                    >
                      <button
                        type="button"
                        role="checkbox"
                        aria-checked={checked}
                        aria-label={`Mark ${task.title} as ${checked ? 'incomplete' : 'complete'}`}
                        onClick={() => handleToggleTask(task.id)}
                        className="shrink-0 -m-2 w-11 h-11 flex items-center justify-center rounded-xl focus:outline-none focus:ring-2 focus:ring-teal-600"
                      >
                        <span
                          className={`w-6 h-6 rounded-lg border-2 flex items-center justify-center transition-colors ${
                            checked
                              ? 'bg-teal-700 border-teal-700 text-white'
                              : 'bg-white dark:bg-stone-900 border-stone-300 dark:border-stone-600 hover:border-teal-600'
                          }`}
                        >
                          {checked && (
                            <svg className="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3">
                              <path d="M20 6 9 17l-5-5" strokeLinecap="round" strokeLinejoin="round" />
                            </svg>
                          )}
                        </span>
                      </button>

                      <div className="flex-1 min-w-0 space-y-1.5">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span
                            className={`text-sm font-semibold leading-snug ${
                              checked
                                ? 'line-through text-stone-400 dark:text-stone-500'
                                : 'text-stone-900 dark:text-stone-100'
                            }`}
                          >
                            {task.title}
                          </span>
                          <span className="shrink-0 text-xs font-mono font-semibold px-2 py-0.5 rounded-md bg-stone-200/70 dark:bg-stone-800 text-stone-700 dark:text-stone-300">
                            {task.minutes}m
                          </span>
                        </div>

                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex items-center gap-1.5">
                            {task.paper_code && (
                              <span className="text-[11px] font-medium px-2 py-0.5 rounded bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300">
                                {formatPaperCode(task.paper_code)}
                              </span>
                            )}
                          </div>
                          <div className="flex items-center gap-3">
                            {task.topic_id && (
                              <Link
                                to={`/resources?node=${encodeURIComponent(task.topic_id)}`}
                                className="inline-flex items-center gap-1 text-xs font-semibold text-amber-800 dark:text-amber-300 hover:underline py-1"
                              >
                                <span>Resources</span>
                              </Link>
                            )}
                            <Link
                              to={action.to}
                              className="inline-flex items-center gap-1 text-xs font-semibold text-teal-700 dark:text-teal-400 hover:underline py-1"
                            >
                              <span>{action.label}</span>
                              <svg className="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                <path d="M5 12h14m-7-7 7 7-7 7" strokeLinecap="round" strokeLinejoin="round" />
                              </svg>
                            </Link>
                          </div>
                        </div>
                      </div>
                    </li>
                  );
                })}
              </ul>
            )}
          </section>

          {/* Study Stopwatch & Manual Logger */}
          {day && (
            <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 shadow-sm p-5 space-y-4">
              <div className="flex items-center justify-between gap-2">
                <h2 className="text-base font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
                  <span>Study Timer &amp; Log</span>
                  <InfoTip
                    title="Study Stopwatch & Log"
                    align="left"
                    text="Run the live stopwatch and tap 'Log to Today', or add manual minutes below. Logged time counts toward your daily study streak."
                  />
                </h2>
                <span className="text-xs font-semibold text-teal-700 dark:text-teal-400">
                  Logged today: {formatMinutes(day.actual_minutes_logged)}
                </span>
              </div>

              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 rounded-xl bg-cream-100 dark:bg-stone-800/70 border border-stone-200/70 dark:border-stone-700/70">
                <div className="font-mono text-3xl font-bold tracking-tight text-stone-900 dark:text-stone-50">
                  {formatDurationSec(elapsedSec)}
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setTimerRunning((r) => !r)}
                    className={`min-h-[44px] px-4 rounded-xl text-sm font-semibold transition-colors ${
                      timerRunning
                        ? 'bg-amber-600 hover:bg-amber-700 text-white'
                        : 'bg-teal-700 hover:bg-teal-800 text-white'
                    }`}
                  >
                    {timerRunning ? 'Pause' : elapsedSec > 0 ? 'Resume' : 'Start'}
                  </button>

                  <button
                    type="button"
                    disabled={elapsedSec === 0}
                    onClick={handleLogStopwatch}
                    className="min-h-[44px] px-3.5 rounded-xl text-sm font-semibold border border-teal-600 text-teal-800 dark:text-teal-300 dark:border-teal-500 hover:bg-teal-50 dark:hover:bg-teal-950/40 disabled:opacity-40 transition-colors"
                  >
                    Log to Today
                  </button>

                  {elapsedSec > 0 && (
                    <button
                      type="button"
                      onClick={() => {
                        setTimerRunning(false);
                        setElapsedSec(0);
                      }}
                      className="min-h-[44px] px-3 rounded-xl text-xs font-medium text-stone-600 dark:text-stone-300 hover:bg-stone-200/70 dark:hover:bg-stone-700"
                    >
                      Reset
                    </button>
                  )}
                </div>
              </div>

              <form onSubmit={handleManualLogSubmit} className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => {
                    handleLogMinutes(15);
                    setNotice('Added 15 min to today.');
                  }}
                  className="min-h-[40px] px-3 rounded-xl text-xs font-semibold bg-stone-100 dark:bg-stone-800 text-stone-700 dark:text-stone-200 hover:bg-stone-200 dark:hover:bg-stone-700"
                >
                  +15m
                </button>
                <button
                  type="button"
                  onClick={() => {
                    handleLogMinutes(30);
                    setNotice('Added 30 min to today.');
                  }}
                  className="min-h-[40px] px-3 rounded-xl text-xs font-semibold bg-stone-100 dark:bg-stone-800 text-stone-700 dark:text-stone-200 hover:bg-stone-200 dark:hover:bg-stone-700"
                >
                  +30m
                </button>
                <input
                  type="number"
                  min={1}
                  max={600}
                  placeholder="Manual min"
                  value={manualMinutes}
                  onChange={(e) => setManualMinutes(e.target.value)}
                  className="w-28 min-h-[40px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                />
                <button
                  type="submit"
                  disabled={!manualMinutes}
                  className="min-h-[40px] px-3.5 rounded-xl text-xs font-semibold bg-stone-900 dark:bg-stone-100 text-white dark:text-stone-900 disabled:opacity-40"
                >
                  Add
                </button>
              </form>
            </section>
          )}

          {/* Daily Notes */}
          {day && (
            <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 shadow-sm p-5 space-y-2.5">
              <div className="flex items-center justify-between">
                <label
                  htmlFor="today-notes"
                  className="text-base font-bold text-stone-900 dark:text-stone-100"
                >
                  Daily Notes &amp; Reflection
                </label>
                <span className="text-xs text-stone-400 dark:text-stone-500">
                  {notesSaving === 'saving'
                    ? 'Saving…'
                    : notesSaving === 'saved'
                      ? 'Saved'
                      : 'Auto-saves'}
                </span>
              </div>
              <textarea
                id="today-notes"
                rows={3}
                value={notesDraft}
                onChange={(e) => handleNotesChange(e.target.value)}
                placeholder="Write weak concepts to revisit, error patterns, or tomorrow's reminders…"
                className="w-full p-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm text-stone-900 dark:text-stone-100 placeholder:text-stone-400 focus:outline-none focus:ring-2 focus:ring-teal-600"
              />
            </section>
          )}
        </div>

        {/* Right column: Upcoming 14 Days Schedule */}
        <aside className="md:col-span-5 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 shadow-sm p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-bold text-stone-900 dark:text-stone-100">
              Upcoming 14 Days
            </h2>
            <span className="text-xs text-stone-500 dark:text-stone-400">
              {upcomingDays.length} day{upcomingDays.length === 1 ? '' : 's'}
            </span>
          </div>

          {upcomingDays.length === 0 ? (
            <p className="text-sm text-stone-500 dark:text-stone-400 py-4 text-center">
              No upcoming scheduled days in this window.
            </p>
          ) : (
            <div className="space-y-2 max-h-[640px] overflow-y-auto pr-1">
              {upcomingDays.map((d) => {
                const isToday = day?.id === d.id;
                const expanded = expandedDayId === d.id;
                const completedCount = d.tasks.filter((t) =>
                  d.completed_task_ids.includes(t.id)
                ).length;

                return (
                  <div
                    key={d.id}
                    className={`rounded-xl border transition-colors ${
                      isToday
                        ? 'border-teal-500 bg-teal-50/40 dark:bg-teal-950/30'
                        : 'border-stone-200/80 dark:border-stone-800 bg-cream-50/50 dark:bg-stone-800/30'
                    }`}
                  >
                    <button
                      type="button"
                      onClick={() => setExpandedDayId(expanded ? null : d.id)}
                      className="w-full text-left px-3.5 py-3 flex items-center justify-between gap-2"
                    >
                      <div className="min-w-0">
                        <div className="flex items-center gap-2">
                          <span className="text-sm font-semibold text-stone-900 dark:text-stone-100">
                            {formatDateShort(d.plan_date)}
                          </span>
                          {isToday && (
                            <span className="text-[10px] font-bold uppercase px-1.5 py-0.5 rounded bg-teal-700 text-white">
                              Today
                            </span>
                          )}
                        </div>
                        <div className="text-xs text-stone-500 dark:text-stone-400 mt-0.5">
                          {d.planned_minutes === 0
                            ? 'Rest day'
                            : `${formatMinutes(d.planned_minutes)} · ${completedCount}/${d.tasks.length} tasks · ${d.phase}`}
                        </div>
                      </div>

                      <div className="flex items-center gap-2 shrink-0">
                        <span
                          className={`text-[11px] font-semibold capitalize px-2 py-0.5 rounded-full border ${statusPillClass(
                            d.status
                          )}`}
                        >
                          {d.status}
                        </span>
                        <svg
                          className={`w-4 h-4 text-stone-400 transition-transform ${
                            expanded ? 'rotate-180' : ''
                          }`}
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          strokeWidth="2"
                        >
                          <path d="m6 9 6 6 6-6" strokeLinecap="round" strokeLinejoin="round" />
                        </svg>
                      </div>
                    </button>

                    {expanded && (
                      <div className="px-3.5 pb-3 pt-1 border-t border-stone-200/60 dark:border-stone-800 space-y-1.5">
                        {d.tasks.length === 0 ? (
                          <p className="text-xs text-stone-500 italic">Rest day — no tasks.</p>
                        ) : (
                          d.tasks.map((t) => {
                            const done = d.completed_task_ids.includes(t.id);
                            return (
                              <div
                                key={t.id}
                                className="flex items-center justify-between gap-2 text-xs"
                              >
                                <span
                                  className={`truncate ${
                                    done
                                      ? 'line-through text-stone-400'
                                      : 'text-stone-700 dark:text-stone-300'
                                  }`}
                                >
                                  {done ? '✓ ' : '• '}
                                  {t.title}
                                </span>
                                <span className="shrink-0 font-mono text-stone-500">
                                  {t.minutes}m
                                </span>
                              </div>
                            );
                          })
                        )}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </aside>
      </div>

      {/* Rebalance Confirmation Modal */}
      <Modal
        open={rebalanceOpen}
        onClose={() => !rebalancing && setRebalanceOpen(false)}
        title="Rebalance Study Plan?"
      >
        <div className="space-y-4">
          <p className="text-sm text-stone-600 dark:text-stone-300 leading-relaxed">
            Rebalancing preserves all past days (and today if you have logged progress) while
            redistributing unfinished syllabus topics evenly across your remaining dates.
          </p>
          <p className="text-xs text-stone-500 dark:text-stone-400">
            If remaining syllabus hours exceed available capacity, topics will be proportionally
            compressed into the revision window so nothing is silently dropped.
          </p>
          <div className="flex items-center justify-end gap-2.5 pt-2">
            <button
              type="button"
              disabled={rebalancing}
              onClick={() => setRebalanceOpen(false)}
              className="min-h-[42px] px-4 rounded-xl text-sm font-medium border border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200 hover:bg-stone-100 dark:hover:bg-stone-800"
            >
              Cancel
            </button>
            <button
              type="button"
              disabled={rebalancing}
              onClick={() => {
                void handleRebalance();
              }}
              className="min-h-[42px] px-4 rounded-xl text-sm font-semibold bg-teal-700 hover:bg-teal-800 text-white disabled:opacity-50"
            >
              {rebalancing ? 'Rebalancing…' : 'Confirm Rebalance'}
            </button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
