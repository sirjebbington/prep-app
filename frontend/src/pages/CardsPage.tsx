import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { api, isNetworkError } from '../api/client';
import type {
  CardBookmarkOut,
  CardOut,
  CardQueueOut,
  ConfidenceLevel,
  QueueCountsOut,
  RatingValue,
  ReviewIn,
  ReviewOut,
  SyllabusTreeNodeOut,
} from '../api/types';
import { CardView } from '../components/CardView';
import { InfoTip } from '../components/InfoTip';
import { useActiveExam } from '../context/ExamContext';
import { useHotkeys } from '../hooks/useHotkeys';
import { makeClientReviewId } from '../lib/format';
import { kvGet, kvSet } from '../offline/db';
import { enqueue } from '../offline/sync';

interface McqSessionMetrics {
  correct: number;
  wrong: number;
  skipped: number;
  ffAttempts: number;
  ffCorrect: number;
  ffWrong: number;
}

const CA_CHIPS: Array<{ value: string; label: string }> = [
  { value: '', label: 'All' },
  { value: '3', label: '3m' },
  { value: '6', label: '6m' },
  { value: '12', label: '12m' },
];

const RATING_BUTTONS: Array<{
  rating: RatingValue;
  label: string;
  keyHint: string;
  baseClass: string;
}> = [
  {
    rating: 1,
    label: 'Again',
    keyHint: '1',
    baseClass:
      'bg-rose-50 hover:bg-rose-100 text-rose-800 border-rose-200 dark:bg-rose-950/50 dark:hover:bg-rose-950 dark:text-rose-200 dark:border-rose-800',
  },
  {
    rating: 2,
    label: 'Hard',
    keyHint: '2',
    baseClass:
      'bg-amber-50 hover:bg-amber-100 text-amber-800 border-amber-200 dark:bg-amber-950/50 dark:hover:bg-amber-950 dark:text-amber-200 dark:border-amber-800',
  },
  {
    rating: 3,
    label: 'Good',
    keyHint: '3',
    baseClass:
      'bg-teal-50 hover:bg-teal-100 text-teal-800 border-teal-200 dark:bg-teal-950/50 dark:hover:bg-teal-950 dark:text-teal-200 dark:border-teal-800',
  },
  {
    rating: 4,
    label: 'Easy',
    keyHint: '4',
    baseClass:
      'bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border-emerald-200 dark:bg-emerald-950/50 dark:hover:bg-emerald-950 dark:text-emerald-200 dark:border-emerald-800',
  },
];

export function CardsPage() {
  const { exam } = useActiveExam();
  const [searchParams, setSearchParams] = useSearchParams();

  // Read filters from URL search params
  const leech = searchParams.get('leech') === '1' || searchParams.get('leech') === 'true';
  const rawMode = searchParams.get('mode');
  const mode: 'due' | 'all' =
    rawMode === 'all' ? 'all' : rawMode === 'due' ? 'due' : leech ? 'all' : 'due';
  const paper = searchParams.get('paper') ?? '';
  const subject = searchParams.get('subject') ?? '';
  const topic = searchParams.get('topic') ?? '';
  const caMonths = searchParams.get('ca_months') ?? '';
  const pyqOnly = searchParams.get('pyq_only') === '1' || searchParams.get('pyq_only') === 'true';
  const bookmarked =
    searchParams.get('bookmarked') === '1' || searchParams.get('bookmarked') === 'true';

  const [syllabus, setSyllabus] = useState<SyllabusTreeNodeOut[]>([]);
  const [cards, setCards] = useState<CardOut[]>([]);
  const [counts, setCounts] = useState<QueueCountsOut>({
    due: 0,
    new_available: 0,
    new_cap_remaining: 0,
    leeches: 0,
  });
  const [currentIndex, setCurrentIndex] = useState(0);
  const [loading, setLoading] = useState(true);
  const [offlineFallback, setOfflineFallback] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [filtersOpen, setFiltersOpen] = useState(false);

  // Per-card study state
  const [revealed, setRevealed] = useState(false);
  const [selectedOption, setSelectedOption] = useState<number | null>(null);
  const [confidence, setConfidence] = useState<ConfidenceLevel | null>(null);
  const [submittingRating, setSubmittingRating] = useState(false);
  const [reviewedInSession, setReviewedInSession] = useState(0);
  const [toast, setToast] = useState<string | null>(null);

  // Running MCQ Exam-Confidence metrics
  const [mcqMetrics, setMcqMetrics] = useState<McqSessionMetrics>({
    correct: 0,
    wrong: 0,
    skipped: 0,
    ffAttempts: 0,
    ffCorrect: 0,
    ffWrong: 0,
  });

  const cardShownAtRef = useRef<number>(Date.now());
  const touchStartRef = useRef<{ x: number; y: number } | null>(null);

  const negativeMarking = exam?.negative_marking ?? 0.25;

  // Load syllabus once for cascading selects
  useEffect(() => {
    let active = true;
    api<SyllabusTreeNodeOut[]>('/syllabus')
      .then((tree) => {
        if (active) setSyllabus(tree);
      })
      .catch(() => {
        // syllabus filters gracefully degrade if offline
      });
    return () => {
      active = false;
    };
  }, []);

  const updateFilter = (updates: Record<string, string | null>) => {
    const next = new URLSearchParams(searchParams);
    for (const [key, val] of Object.entries(updates)) {
      if (val === null || val === '') {
        next.delete(key);
      } else {
        next.set(key, val);
      }
    }
    setSearchParams(next, { replace: true });
  };

  // Cascading syllabus options
  const selectedPaperNode = useMemo(
    () => syllabus.find((p) => p.paper_code === paper || p.id === paper) ?? null,
    [syllabus, paper]
  );

  const subjectNodes = useMemo(() => {
    if (selectedPaperNode) return selectedPaperNode.children;
    return syllabus.flatMap((p) => p.children);
  }, [syllabus, selectedPaperNode]);

  const selectedSubjectNode = useMemo(
    () => subjectNodes.find((s) => s.id === subject) ?? null,
    [subjectNodes, subject]
  );

  const topicNodes = useMemo(() => {
    if (selectedSubjectNode) return selectedSubjectNode.children;
    return subjectNodes.flatMap((s) => s.children);
  }, [subjectNodes, selectedSubjectNode]);

  const fetchQueue = useCallback(async () => {
    setLoading(true);
    setError(null);
    setOfflineFallback(false);

    const params = new URLSearchParams();
    params.set('mode', mode);
    if (paper) params.set('paper', paper);
    if (subject) params.set('subject', subject);
    if (topic) params.set('topic', topic);
    if (caMonths) params.set('ca_months', caMonths);
    if (pyqOnly) params.set('pyq_only', 'true');
    if (leech) params.set('leech', 'true');
    if (bookmarked) params.set('bookmarked', 'true');

    try {
      const data = await api<CardQueueOut>(`/cards/queue?${params.toString()}`);
      setCards(data.cards);
      setCounts(data.counts);
      setCurrentIndex(0);
      setRevealed(false);
      setSelectedOption(null);
      setConfidence(null);
      cardShownAtRef.current = Date.now();

      if (mode === 'due') {
        void kvSet('dueSnapshot', data);
      }
    } catch (err) {
      if (isNetworkError(err)) {
        const snapshot = await kvGet<CardQueueOut>('dueSnapshot');
        if (snapshot) {
          setCards(snapshot.cards);
          setCounts(snapshot.counts);
          setCurrentIndex(0);
          setRevealed(false);
          setSelectedOption(null);
          setConfidence(null);
          cardShownAtRef.current = Date.now();
          setOfflineFallback(true);
        } else {
          setError('Offline and no due deck snapshot has been cached yet.');
        }
      } else {
        setError(err instanceof Error ? err.message : 'Failed to load card queue');
      }
    } finally {
      setLoading(false);
    }
  }, [mode, paper, subject, topic, caMonths, pyqOnly, leech, bookmarked]);

  useEffect(() => {
    void fetchQueue();
  }, [fetchQueue]);

  const currentCard = cards[currentIndex] ?? null;

  const isCurrentMcq = Boolean(
    currentCard &&
      currentCard.card_type === 'mcq' &&
      Array.isArray(currentCard.options) &&
      currentCard.options.length > 0 &&
      currentCard.correct_option_index !== null
  );

  const computedMcqOutcome = useMemo((): {
    effectiveConfidence: ConfidenceLevel | null;
    isCorrect: boolean | null;
    suggestedRating: RatingValue | null;
  } => {
    if (!isCurrentMcq || !currentCard) {
      return { effectiveConfidence: null, isCorrect: null, suggestedRating: null };
    }
    const skipped = confidence === 'skip' || selectedOption === null;
    if (skipped) {
      return {
        effectiveConfidence: 'skip',
        isCorrect: null,
        suggestedRating: 1,
      };
    }
    const correct = selectedOption === currentCard.correct_option_index;
    const effConf: ConfidenceLevel = confidence ?? 'sure';
    let suggested: RatingValue = 3;
    if (!correct) {
      suggested = 1;
    } else if (effConf === 'guess' || effConf === 'fifty_fifty') {
      suggested = 2;
    } else {
      suggested = 3;
    }
    return {
      effectiveConfidence: effConf,
      isCorrect: correct,
      suggestedRating: suggested,
    };
  }, [isCurrentMcq, currentCard, confidence, selectedOption]);

  const handleReveal = useCallback(() => {
    if (!currentCard || revealed) return;
    setRevealed(true);
  }, [currentCard, revealed]);

  const goToCard = useCallback(
    (nextIndex: number) => {
      if (nextIndex < 0 || nextIndex >= cards.length) return;
      setCurrentIndex(nextIndex);
      setRevealed(false);
      setSelectedOption(null);
      setConfidence(null);
      cardShownAtRef.current = Date.now();
    },
    [cards.length]
  );

  const handleToggleBookmark = useCallback(async () => {
    if (!currentCard) return;
    const cardId = currentCard.id;
    const wasBookmarked = currentCard.tags.includes('bookmarked');

    // Optimistic update
    setCards((prev) =>
      prev.map((c) => {
        if (c.id !== cardId) return c;
        const nextTags = wasBookmarked
          ? c.tags.filter((t) => t !== 'bookmarked')
          : [...c.tags, 'bookmarked'];
        return { ...c, tags: nextTags };
      })
    );

    try {
      const res = await api<CardBookmarkOut>(`/cards/${cardId}/bookmark`, { method: 'POST' });
      setCards((prev) =>
        prev.map((c) => (c.id === res.card_id ? { ...c, tags: res.tags } : c))
      );
    } catch {
      // Revert if failed
      setCards((prev) =>
        prev.map((c) => {
          if (c.id !== cardId) return c;
          const reverted = wasBookmarked
            ? [...c.tags.filter((t) => t !== 'bookmarked'), 'bookmarked']
            : c.tags.filter((t) => t !== 'bookmarked');
          return { ...c, tags: reverted };
        })
      );
    }
  }, [currentCard]);

  const handleRate = useCallback(
    async (rating: RatingValue) => {
      if (!currentCard || !revealed || submittingRating) return;

      setSubmittingRating(true);
      const timeTakenMs = Math.max(0, Date.now() - cardShownAtRef.current);
      const reviewedAt = new Date().toISOString();
      const clientReviewId = makeClientReviewId();

      const reviewPayload: ReviewIn = {
        rating,
        time_taken_ms: timeTakenMs,
        reviewed_at: reviewedAt,
        client_review_id: clientReviewId,
      };

      if (isCurrentMcq) {
        reviewPayload.confidence = computedMcqOutcome.effectiveConfidence;
        reviewPayload.is_correct = computedMcqOutcome.isCorrect;

        // Update running session metrics
        setMcqMetrics((prev) => {
          const effConf = computedMcqOutcome.effectiveConfidence;
          const corr = computedMcqOutcome.isCorrect;
          const isSkip = effConf === 'skip' || corr === null;
          return {
            correct: prev.correct + (corr === true ? 1 : 0),
            wrong: prev.wrong + (corr === false ? 1 : 0),
            skipped: prev.skipped + (isSkip ? 1 : 0),
            ffAttempts: prev.ffAttempts + (effConf === 'fifty_fifty' ? 1 : 0),
            ffCorrect: prev.ffCorrect + (effConf === 'fifty_fifty' && corr === true ? 1 : 0),
            ffWrong: prev.ffWrong + (effConf === 'fifty_fifty' && corr === false ? 1 : 0),
          };
        });
      }

      const cardId = currentCard.id;
      const sendOrQueue = async () => {
        if (!navigator.onLine) {
          await enqueue('review', { card_id: cardId, ...reviewPayload });
          setToast('Saved offline — queued for sync');
          return;
        }
        try {
          const res = await api<ReviewOut>(`/cards/${cardId}/review`, {
            method: 'POST',
            body: reviewPayload,
          });
          const intervalText =
            res.interval_days < 1
              ? 'review today'
              : `next in ${res.interval_days.toFixed(res.interval_days < 10 ? 1 : 0)}d`;
          setToast(res.is_leech ? `Marked leech · ${intervalText}` : `Scheduled · ${intervalText}`);
        } catch (err) {
          if (isNetworkError(err)) {
            await enqueue('review', { card_id: cardId, ...reviewPayload });
            setToast('Saved offline — queued for sync');
          } else {
            setToast(err instanceof Error ? err.message : 'Review failed');
          }
        }
      };

      await sendOrQueue();

      // Remove from cached due snapshot so offline reload doesn't repeat reviewed cards
      if (mode === 'due') {
        const remainingCards = cards.slice(currentIndex + 1);
        void kvSet('dueSnapshot', {
          cards: remainingCards,
          counts: {
            ...counts,
            due: Math.max(0, counts.due - (currentCard.is_new ? 0 : 1)),
          },
        });
      }

      setReviewedInSession((n) => n + 1);
      setCurrentIndex((idx) => idx + 1);
      setRevealed(false);
      setSelectedOption(null);
      setConfidence(null);
      cardShownAtRef.current = Date.now();
      setSubmittingRating(false);
    },
    [
      currentCard,
      revealed,
      submittingRating,
      isCurrentMcq,
      computedMcqOutcome,
      mode,
      cards,
      currentIndex,
      counts,
    ]
  );

  // Clear toast automatically
  useEffect(() => {
    if (!toast) return;
    const t = window.setTimeout(() => setToast(null), 2600);
    return () => window.clearTimeout(t);
  }, [toast]);

  // Keyboard shortcuts
  useHotkeys(
    {
      Space: (e) => {
        if (!currentCard || revealed) return;
        e.preventDefault();
        handleReveal();
      },
      '1': () => {
        if (revealed) void handleRate(1);
      },
      '2': () => {
        if (revealed) void handleRate(2);
      },
      '3': () => {
        if (revealed) void handleRate(3);
      },
      '4': () => {
        if (revealed) void handleRate(4);
      },
      b: () => {
        if (currentCard) void handleToggleBookmark();
      },
      ArrowLeft: () => {
        if (currentIndex > 0) goToCard(currentIndex - 1);
      },
      ArrowRight: () => {
        if (currentIndex < cards.length - 1) goToCard(currentIndex + 1);
      },
    },
    Boolean(currentCard)
  );

  const handleTouchStart = (e: React.TouchEvent) => {
    const touch = e.touches[0];
    if (!touch) return;
    touchStartRef.current = { x: touch.clientX, y: touch.clientY };
  };

  const handleTouchEnd = (e: React.TouchEvent) => {
    if (!touchStartRef.current || revealed) return;
    const touch = e.changedTouches[0];
    if (!touch) return;
    const dx = Math.abs(touch.clientX - touchStartRef.current.x);
    const dy = Math.abs(touch.clientY - touchStartRef.current.y);
    touchStartRef.current = null;
    if (dx >= 55 && dy < 45) {
      handleReveal();
    }
  };

  const activeFilterCount =
    (paper ? 1 : 0) +
    (subject ? 1 : 0) +
    (topic ? 1 : 0) +
    (caMonths ? 1 : 0) +
    (pyqOnly ? 1 : 0) +
    (leech ? 1 : 0) +
    (bookmarked ? 1 : 0);

  const mcqTotalSeen = mcqMetrics.correct + mcqMetrics.wrong + mcqMetrics.skipped;
  const mcqNet = mcqMetrics.correct - negativeMarking * mcqMetrics.wrong;
  const ffNet = mcqMetrics.ffCorrect - negativeMarking * mcqMetrics.ffWrong;

  return (
    <div className="max-w-3xl mx-auto space-y-4 pb-24 md:pb-6">
      {/* Header + Queue Counters */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-stone-900 dark:text-stone-50">
            Flashcards
          </h1>
          <div className="flex flex-wrap items-center gap-2 mt-1 text-xs text-stone-500 dark:text-stone-400">
            <span>
              <strong className="text-teal-700 dark:text-teal-400">{counts.due}</strong> due
            </span>
            <span>·</span>
            <span>
              <strong className="text-stone-800 dark:text-stone-200">{counts.new_available}</strong>{' '}
              new ({counts.new_cap_remaining} cap left)
            </span>
            {counts.leeches > 0 && (
              <>
                <span>·</span>
                <span className="text-rose-600 dark:text-rose-400 font-medium">
                  {counts.leeches} leech{counts.leeches === 1 ? '' : 'es'}
                </span>
              </>
            )}
          </div>
        </div>

        <div className="flex items-center gap-2">
          {/* Mode Segmented Toggle */}
          <div className="inline-flex items-center gap-1.5">
            <div className="inline-flex rounded-xl bg-stone-200/70 dark:bg-stone-800 p-1">
              <button
                type="button"
                onClick={() => updateFilter({ mode: 'due' })}
                className={`min-h-[36px] px-3.5 rounded-lg text-xs font-semibold transition-all ${
                  mode === 'due'
                    ? 'bg-white dark:bg-stone-900 text-teal-800 dark:text-teal-300 shadow-sm'
                    : 'text-stone-600 dark:text-stone-400'
                }`}
              >
                Due
              </button>
              <button
                type="button"
                onClick={() => updateFilter({ mode: 'all' })}
                className={`min-h-[36px] px-3.5 rounded-lg text-xs font-semibold transition-all ${
                  mode === 'all'
                    ? 'bg-white dark:bg-stone-900 text-teal-800 dark:text-teal-300 shadow-sm'
                    : 'text-stone-600 dark:text-stone-400'
                }`}
              >
                All
              </button>
            </div>
            <InfoTip
              title="Due vs All Mode"
              align="right"
              text="Due shows cards scheduled by FSRS for today plus your daily new-card cap in a 60% Static / 40% Current Affairs mix. All lets you browse every matching card in the deck freely using Previous / Next."
            />
          </div>

          <button
            type="button"
            onClick={() => setFiltersOpen((o) => !o)}
            className="min-h-[40px] px-3 rounded-xl text-xs font-semibold border border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-900 text-stone-700 dark:text-stone-200 inline-flex items-center gap-1.5"
          >
            <span>Filters</span>
            {activeFilterCount > 0 && (
              <span className="px-1.5 py-0.5 rounded-full text-[10px] bg-teal-700 text-white">
                {activeFilterCount}
              </span>
            )}
          </button>
        </div>
      </div>

      {/* Filter Bar (always open on md+, collapsible on mobile) */}
      <div
        className={`${
          filtersOpen ? 'block' : 'hidden md:block'
        } rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-4 space-y-3 shadow-sm`}
      >
        <div className="flex items-center justify-between gap-2">
          <span className="text-[11px] font-semibold uppercase tracking-wide text-stone-500 dark:text-stone-400 inline-flex items-center gap-1.5">
            <span>Syllabus Scope</span>
            <InfoTip
              title="Syllabus Filters"
              align="left"
              text="Narrow your flashcard deck to a specific OPSC ASO Paper, Subject, or Topic (including Odia grammar and Paper IV Computer practicals)."
            />
          </span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
          <select
            aria-label="Filter by Paper"
            value={paper}
            onChange={(e) =>
              updateFilter({
                paper: e.target.value || null,
                subject: null,
                topic: null,
              })
            }
            className="min-h-[40px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs font-medium text-stone-800 dark:text-stone-200 focus:outline-none focus:ring-2 focus:ring-teal-600"
          >
            <option value="">All Papers</option>
            {syllabus.map((p) => (
              <option key={p.id} value={p.paper_code ?? p.id}>
                {p.title}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by Subject"
            value={subject}
            onChange={(e) =>
              updateFilter({
                subject: e.target.value || null,
                topic: null,
              })
            }
            className="min-h-[40px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs font-medium text-stone-800 dark:text-stone-200 focus:outline-none focus:ring-2 focus:ring-teal-600"
          >
            <option value="">All Subjects</option>
            {subjectNodes.map((s) => (
              <option key={s.id} value={s.id}>
                {s.title}
              </option>
            ))}
          </select>

          <select
            aria-label="Filter by Topic"
            value={topic}
            onChange={(e) => updateFilter({ topic: e.target.value || null })}
            className="min-h-[40px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs font-medium text-stone-800 dark:text-stone-200 focus:outline-none focus:ring-2 focus:ring-teal-600"
          >
            <option value="">All Topics</option>
            {topicNodes.map((t) => (
              <option key={t.id} value={t.id}>
                {t.title}
              </option>
            ))}
          </select>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2.5 pt-1">
          {/* Current Affairs Chips */}
          <div className="flex items-center gap-1.5 flex-wrap">
            <span className="text-[11px] font-semibold uppercase tracking-wide text-stone-500 dark:text-stone-400 mr-1 inline-flex items-center gap-1">
              <span>CA:</span>
              <InfoTip
                title="Current Affairs Window"
                align="left"
                text="Filter to Current Affairs cards tagged within the last 3, 6, or 12 months. Choose All to study both Static GK and Current Affairs together."
              />
            </span>
            {CA_CHIPS.map((chip) => {
              const active = caMonths === chip.value;
              return (
                <button
                  key={chip.label}
                  type="button"
                  onClick={() => updateFilter({ ca_months: chip.value || null })}
                  className={`min-h-[34px] px-2.5 rounded-lg text-xs font-semibold border transition-colors ${
                    active
                      ? 'bg-amber-600 text-white border-amber-600'
                      : 'bg-cream-50 dark:bg-stone-800 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-300 hover:border-amber-400'
                  }`}
                >
                  {chip.label}
                </button>
              );
            })}
          </div>

          {/* Toggle Pills */}
          <div className="flex items-center gap-1.5 flex-wrap">
            <div className="inline-flex items-center gap-1">
              <button
                type="button"
                onClick={() => updateFilter({ pyq_only: pyqOnly ? null : '1' })}
                className={`min-h-[34px] px-3 rounded-lg text-xs font-semibold border transition-colors ${
                  pyqOnly
                    ? 'bg-teal-700 text-white border-teal-700'
                    : 'bg-cream-50 dark:bg-stone-800 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-300'
                }`}
              >
                PYQ-only
              </button>
              <InfoTip
                title="PYQ-Only Deck"
                text="Show only flashcards you converted from Previous Year Questions using 'Send to Flashcards'."
              />
            </div>

            <div className="inline-flex items-center gap-1">
              <button
                type="button"
                onClick={() =>
                  updateFilter({
                    leech: leech ? null : '1',
                    mode: !leech ? 'all' : mode,
                  })
                }
                className={`min-h-[34px] px-3 rounded-lg text-xs font-semibold border transition-colors ${
                  leech
                    ? 'bg-rose-600 text-white border-rose-600'
                    : 'bg-cream-50 dark:bg-stone-800 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-300'
                }`}
              >
                Leech Deck
              </button>
              <InfoTip
                title="Leech / Confusion Deck"
                text="Auto-flags cards where you pressed 'Again' 4 or more times so you can drill stubborn confusion points."
              />
            </div>

            <div className="inline-flex items-center gap-1">
              <button
                type="button"
                onClick={() => updateFilter({ bookmarked: bookmarked ? null : '1' })}
                className={`min-h-[34px] px-3 rounded-lg text-xs font-semibold border transition-colors ${
                  bookmarked
                    ? 'bg-amber-600 text-white border-amber-600'
                    : 'bg-cream-50 dark:bg-stone-800 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-300'
                }`}
              >
                Bookmarked
              </button>
              <InfoTip
                title="Bookmarked Cards"
                align="right"
                text="Shows only cards you starred using the bookmark button or the 'B' keyboard shortcut."
              />
            </div>

            {activeFilterCount > 0 && (
              <button
                type="button"
                onClick={() => setSearchParams({ mode }, { replace: true })}
                className="min-h-[34px] px-2.5 text-xs font-medium text-stone-500 hover:text-stone-800 dark:hover:text-stone-200 underline"
              >
                Reset
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Running MCQ Session Metrics Pill */}
      {mcqTotalSeen > 0 && (
        <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 rounded-xl bg-teal-50/80 dark:bg-teal-950/40 border border-teal-200/80 dark:border-teal-800 text-xs">
          <div className="font-semibold text-teal-900 dark:text-teal-200">
            MCQ Session Net:{' '}
            <span className={mcqNet >= 0 ? 'text-emerald-700 dark:text-emerald-300' : 'text-rose-600 dark:text-rose-300'}>
              {mcqNet >= 0 ? `+${mcqNet.toFixed(2)}` : mcqNet.toFixed(2)}
            </span>{' '}
            <span className="font-normal text-stone-600 dark:text-stone-300">
              ({mcqMetrics.correct}R · {mcqMetrics.wrong}W · {mcqMetrics.skipped}S, −{negativeMarking})
            </span>
          </div>
          {mcqMetrics.ffAttempts > 0 && (
            <span
              className={`px-2 py-0.5 rounded-full font-semibold ${
                ffNet >= 0
                  ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900/60 dark:text-emerald-200'
                  : 'bg-rose-100 text-rose-800 dark:bg-rose-900/60 dark:text-rose-200'
              }`}
            >
              50-50 Net: {ffNet >= 0 ? `+${ffNet.toFixed(2)} (+EV)` : `${ffNet.toFixed(2)} (−EV)`}
            </span>
          )}
        </div>
      )}

      {offlineFallback && (
        <div className="rounded-xl px-4 py-2.5 text-xs bg-amber-50 dark:bg-amber-950/50 border border-amber-200 dark:border-amber-800 text-amber-900 dark:text-amber-200">
          Offline study mode — reviewing cached due snapshot. Ratings are queued and synced when back
          online.
        </div>
      )}

      {toast && (
        <div className="text-center">
          <span className="inline-block px-3.5 py-1.5 rounded-full text-xs font-semibold bg-stone-900 text-white dark:bg-stone-100 dark:text-stone-900 shadow-sm">
            {toast}
          </span>
        </div>
      )}

      {error && (
        <div className="rounded-xl p-4 bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-800 text-sm text-rose-800 dark:text-rose-200">
          {error}
        </div>
      )}

      {/* Study Deck Area */}
      {loading ? (
        <div className="h-80 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 animate-pulse" />
      ) : !currentCard ? (
        <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-8 sm:p-10 text-center space-y-4 shadow-sm">
          <div className="mx-auto w-12 h-12 rounded-2xl bg-emerald-50 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300 flex items-center justify-center">
            <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
              <path d="M20 6 9 17l-5-5" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          </div>
          <div className="space-y-1">
            <h2 className="text-lg font-bold text-stone-900 dark:text-stone-50">
              {reviewedInSession > 0 ? 'Queue Complete!' : 'No Cards Match These Filters'}
            </h2>
            <p className="text-sm text-stone-500 dark:text-stone-400">
              {reviewedInSession > 0
                ? `You reviewed ${reviewedInSession} card${reviewedInSession === 1 ? '' : 's'} this session.`
                : mode === 'due'
                  ? 'You have caught up on due cards for this filter. Switch to All to browse or adjust filters.'
                  : 'Try clearing some filters to see more cards.'}
            </p>
          </div>
          <div className="flex flex-wrap items-center justify-center gap-2.5 pt-2">
            {cards.length > 0 && currentIndex >= cards.length && (
              <button
                type="button"
                onClick={() => goToCard(cards.length - 1)}
                className="min-h-[44px] px-4 rounded-xl text-sm font-semibold border border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200 hover:bg-stone-100 dark:hover:bg-stone-800"
              >
                ← Back to Last Card
              </button>
            )}
            <button
              type="button"
              onClick={() => {
                void fetchQueue();
              }}
              className="min-h-[44px] px-4 rounded-xl text-sm font-semibold bg-teal-700 hover:bg-teal-800 text-white"
            >
              Refresh Queue
            </button>
            {mode === 'due' && (
              <button
                type="button"
                onClick={() => updateFilter({ mode: 'all' })}
                className="min-h-[44px] px-4 rounded-xl text-sm font-semibold border border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200 hover:bg-stone-100 dark:hover:bg-stone-800"
              >
                Browse All Cards
              </button>
            )}
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          {/* Progress bar + Prev / Next Navigation */}
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-stone-500 dark:text-stone-400 px-1">
            <div className="flex items-center gap-2">
              <span>
                Card <strong>{currentIndex + 1}</strong> of <strong>{cards.length}</strong>
              </span>
              <InfoTip
                title="Card Navigation"
                align="left"
                text="Use Previous and Next (or Left/Right arrow keys) to browse cards freely without rating, or rate Again / Hard / Good / Easy after revealing to schedule via FSRS."
              />
            </div>
            <span className="hidden sm:inline">
              Shortcuts: Space flip · ←/→ prev/next · 1–4 rate · B bookmark
            </span>
          </div>
          <div className="h-1.5 rounded-full bg-stone-200 dark:bg-stone-800 overflow-hidden">
            <div
              className="h-full bg-teal-600 dark:bg-teal-400 transition-all duration-300"
              style={{ width: `${Math.min(100, ((currentIndex + 1) / cards.length) * 100)}%` }}
            />
          </div>

          <div onTouchStart={handleTouchStart} onTouchEnd={handleTouchEnd}>
            <CardView
              card={currentCard}
              revealed={revealed}
              onReveal={handleReveal}
              isBookmarked={currentCard.tags.includes('bookmarked')}
              onToggleBookmark={() => {
                void handleToggleBookmark();
              }}
              negativeMarking={negativeMarking}
              selectedOption={selectedOption}
              onSelectOption={(idx) => {
                setSelectedOption(idx);
                if (confidence === 'skip') setConfidence(null);
              }}
              confidence={confidence}
              onSelectConfidence={(c) => {
                setConfidence(c);
                if (c === 'skip') setSelectedOption(null);
              }}
              suggestedRating={computedMcqOutcome.suggestedRating}
            />
          </div>

          {/* Previous / Next Card Navigation Bar */}
          <div className="flex items-center justify-between gap-3">
            <button
              type="button"
              disabled={currentIndex <= 0}
              onClick={() => goToCard(currentIndex - 1)}
              className="min-h-[44px] px-4 sm:px-5 rounded-xl text-sm font-semibold border border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-900 text-stone-800 dark:text-stone-100 hover:bg-stone-50 dark:hover:bg-stone-800 disabled:opacity-40 transition-colors"
            >
              ← Previous
            </button>
            <span className="text-xs font-medium text-stone-500 dark:text-stone-400">
              {currentIndex + 1} / {cards.length}
            </span>
            <button
              type="button"
              disabled={currentIndex >= cards.length - 1}
              onClick={() => goToCard(currentIndex + 1)}
              className="min-h-[44px] px-4 sm:px-5 rounded-xl text-sm font-semibold border border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-900 text-stone-800 dark:text-stone-100 hover:bg-stone-50 dark:hover:bg-stone-800 disabled:opacity-40 transition-colors"
            >
              Next →
            </button>
          </div>

          {/* FSRS Rating Bar — pinned above mobile bottom nav when revealed, static on md+ */}
          {revealed && (
            <div className="fixed bottom-16 inset-x-0 z-20 px-4 py-2.5 bg-cream-100/95 dark:bg-stone-950/95 backdrop-blur-md border-t border-stone-200 dark:border-stone-800 md:static md:p-0 md:bg-transparent md:dark:bg-transparent md:border-none md:backdrop-blur-none">
              <div className="max-w-3xl mx-auto space-y-2">
                <div className="hidden md:flex items-center gap-1.5 text-xs text-stone-500 dark:text-stone-400">
                  <span className="font-semibold uppercase tracking-wide">Rate Recall (FSRS)</span>
                  <InfoTip
                    title="FSRS Recall Ratings"
                    align="left"
                    text="1 Again = forgot (short relearn step, adds a lapse); 2 Hard = recalled with effort; 3 Good = solid recall (ideal); 4 Easy = effortless (longer interval, capped before your exam date)."
                  />
                </div>
                <div className="grid grid-cols-4 gap-2 sm:gap-3">
                  {RATING_BUTTONS.map((btn) => {
                    const isSuggested =
                      isCurrentMcq && computedMcqOutcome.suggestedRating === btn.rating;
                    return (
                      <button
                        key={btn.rating}
                        type="button"
                        disabled={submittingRating}
                        onClick={() => {
                          void handleRate(btn.rating);
                        }}
                        className={`min-h-[48px] px-2 py-2 rounded-xl border font-semibold text-xs sm:text-sm flex flex-col items-center justify-center transition-all active:scale-95 disabled:opacity-50 ${
                          btn.baseClass
                        } ${
                          isSuggested
                            ? 'ring-2 ring-teal-600 dark:ring-teal-400 shadow-sm'
                            : ''
                        }`}
                      >
                        <span className="flex items-center gap-1">
                          <span className="font-mono text-[11px] opacity-70">{btn.keyHint}</span>
                          <span>{btn.label}</span>
                        </span>
                        {isSuggested && (
                          <span className="text-[10px] font-medium opacity-80 leading-none mt-0.5">
                            Suggested
                          </span>
                        )}
                      </button>
                    );
                  })}
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
