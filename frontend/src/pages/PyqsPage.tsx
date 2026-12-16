import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import { api } from '../api/client';
import type {
  CardOut,
  CategoryCode,
  MockAnswerIn,
  MockListItemOut,
  MockMode,
  MockResultOut,
  MockStartIn,
  MockStartOut,
  MockSubmitIn,
  PyqBookmarkOut,
  PyqMetaOut,
  PyqOut,
  SyllabusTreeNodeOut,
} from '../api/types';
import { InfoTip } from '../components/InfoTip';
import { Modal } from '../components/Modal';
import { useActiveExam } from '../context/ExamContext';
import { useHotkeys } from '../hooks/useHotkeys';
import {
  flattenSyllabusTopics,
  formatDateTimeShort,
  formatDurationSec,
  formatPaperCode,
} from '../lib/format';
import {
  getActiveMock,
  getCategory,
  setActiveMock,
  type PersistedMockSession,
} from '../lib/prefs';

type PyqTab = 'practice' | 'mock' | 'history';
const LETTERS = ['A', 'B', 'C', 'D', 'E', 'F'];

export function PyqsPage() {
  const { exam } = useActiveExam();
  const location = useLocation();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  const isMockPath = location.pathname.startsWith('/pyqs/mock');
  const [activeTab, setActiveTab] = useState<PyqTab>(() =>
    isMockPath ? 'mock' : 'practice'
  );

  useEffect(() => {
    if (isMockPath) {
      setActiveTab('mock');
    }
  }, [isMockPath]);

  const [category, setCategoryState] = useState<CategoryCode>(() => getCategory());
  useEffect(() => {
    const onCat = (e: Event) => {
      const ce = e as CustomEvent<CategoryCode>;
      if (ce.detail) setCategoryState(ce.detail);
    };
    window.addEventListener('prep:category-change', onCat);
    return () => window.removeEventListener('prep:category-change', onCat);
  }, []);

  // Shared metadata
  const [syllabus, setSyllabus] = useState<SyllabusTreeNodeOut[]>([]);
  const [meta, setMeta] = useState<PyqMetaOut>({ years: [], papers: [], total: 0 });

  useEffect(() => {
    let active = true;
    Promise.all([
      api<SyllabusTreeNodeOut[]>('/syllabus').catch(() => [] as SyllabusTreeNodeOut[]),
      api<PyqMetaOut>('/pyqs/meta').catch(() => ({ years: [], papers: [], total: 0 })),
    ]).then(([tree, m]) => {
      if (!active) return;
      setSyllabus(tree);
      setMeta(m);
    });
    return () => {
      active = false;
    };
  }, []);

  const flatTopics = useMemo(() => flattenSyllabusTopics(syllabus), [syllabus]);

  // =========================================================================
  // PRACTICE TAB STATE
  // =========================================================================
  const filterPaper = searchParams.get('paper') ?? '';
  const filterSubject = searchParams.get('subject') ?? '';
  const filterTopic = searchParams.get('topic') ?? '';
  const filterYear = searchParams.get('year') ?? '';
  const filterBookmarked =
    searchParams.get('bookmarked') === '1' || searchParams.get('bookmarked') === 'true';

  const [pyqs, setPyqs] = useState<PyqOut[]>([]);
  const [pyqLoading, setPyqLoading] = useState(false);
  const [pyqError, setPyqError] = useState<string | null>(null);
  const [practiceIdx, setPracticeIdx] = useState(0);
  const [practiceSelected, setPracticeSelected] = useState<number | null>(null);
  const [practiceRevealed, setPracticeRevealed] = useState(false);
  const [convertingId, setConvertingId] = useState<number | null>(null);

  const selectedPaperNode = useMemo(
    () => syllabus.find((p) => p.paper_code === filterPaper || p.id === filterPaper) ?? null,
    [syllabus, filterPaper]
  );
  const subjectNodes = useMemo(
    () => (selectedPaperNode ? selectedPaperNode.children : syllabus.flatMap((p) => p.children)),
    [syllabus, selectedPaperNode]
  );
  const selectedSubjectNode = useMemo(
    () => subjectNodes.find((s) => s.id === filterSubject) ?? null,
    [subjectNodes, filterSubject]
  );
  const topicNodes = useMemo(
    () => (selectedSubjectNode ? selectedSubjectNode.children : subjectNodes.flatMap((s) => s.children)),
    [subjectNodes, selectedSubjectNode]
  );

  const updatePracticeFilter = (updates: Record<string, string | null>) => {
    const next = new URLSearchParams(searchParams);
    for (const [k, v] of Object.entries(updates)) {
      if (v === null || v === '') next.delete(k);
      else next.set(k, v);
    }
    setSearchParams(next, { replace: true });
  };

  const loadPyqs = useCallback(async () => {
    setPyqLoading(true);
    setPyqError(null);
    const params = new URLSearchParams();
    if (filterPaper) params.set('paper', filterPaper);
    if (filterSubject) params.set('subject', filterSubject);
    if (filterTopic) params.set('topic', filterTopic);
    if (filterYear) params.set('year', filterYear);
    if (filterBookmarked) params.set('bookmarked', 'true');

    try {
      const qs = params.toString();
      const rows = await api<PyqOut[]>(`/pyqs${qs ? `?${qs}` : ''}`);
      setPyqs(rows);
      setPracticeIdx(0);
      setPracticeSelected(null);
      setPracticeRevealed(false);
    } catch (err) {
      setPyqError(err instanceof Error ? err.message : 'Failed to load PYQs');
    } finally {
      setPyqLoading(false);
    }
  }, [filterPaper, filterSubject, filterTopic, filterYear, filterBookmarked]);

  useEffect(() => {
    if (activeTab === 'practice') {
      void loadPyqs();
    }
  }, [activeTab, loadPyqs]);

  const currentPyq = pyqs[practiceIdx] ?? null;

  const goPracticeTo = useCallback(
    (nextIdx: number) => {
      if (nextIdx < 0 || nextIdx >= pyqs.length) return;
      setPracticeIdx(nextIdx);
      setPracticeSelected(null);
      setPracticeRevealed(false);
    },
    [pyqs.length]
  );

  const handleTogglePyqBookmark = useCallback(async () => {
    if (!currentPyq) return;
    const id = currentPyq.id;
    const prevVal = currentPyq.is_bookmarked;
    setPyqs((list) =>
      list.map((p) => (p.id === id ? { ...p, is_bookmarked: !prevVal } : p))
    );
    try {
      const res = await api<PyqBookmarkOut>(`/pyqs/${id}/bookmark`, { method: 'POST' });
      setPyqs((list) =>
        list.map((p) => (p.id === res.id ? { ...p, is_bookmarked: res.is_bookmarked } : p))
      );
    } catch {
      setPyqs((list) =>
        list.map((p) => (p.id === id ? { ...p, is_bookmarked: prevVal } : p))
      );
    }
  }, [currentPyq]);

  const handleSendPyqToCard = async (pyqId: number): Promise<string | null> => {
    setConvertingId(pyqId);
    try {
      const card = await api<CardOut>(`/pyqs/${pyqId}/to-card`, { method: 'POST' });
      setPyqs((list) =>
        list.map((p) => (p.id === pyqId ? { ...p, converted_card_id: card.id } : p))
      );
      setConvertedResultPyqIds((prev) => new Set(prev).add(pyqId));
      return card.id;
    } catch (err) {
      setPyqError(err instanceof Error ? err.message : 'Could not convert PYQ to flashcard');
      return null;
    } finally {
      setConvertingId(null);
    }
  };

  useHotkeys(
    {
      b: () => {
        if (activeTab === 'practice' && currentPyq) void handleTogglePyqBookmark();
      },
      ArrowRight: () => {
        if (activeTab === 'practice') goPracticeTo(practiceIdx + 1);
      },
      ArrowLeft: () => {
        if (activeTab === 'practice') goPracticeTo(practiceIdx - 1);
      },
    },
    activeTab === 'practice' && Boolean(currentPyq)
  );

  // =========================================================================
  // MOCK TAB STATE (Setup -> Runner -> Result)
  // =========================================================================
  const [mockMode, setMockMode] = useState<MockMode>('pyq_paper');
  const [mockPaper, setMockPaper] = useState<string>(() => searchParams.get('paper') ?? 'paper_1');
  const [mockYear, setMockYear] = useState<string>('');
  const [mockTopicId, setMockTopicId] = useState<string>('');
  const [mockCount, setMockCount] = useState<number>(20);
  const [startingMock, setStartingMock] = useState(false);
  const [mockError, setMockError] = useState<string | null>(null);

  const [session, setSession] = useState<PersistedMockSession | null>(() => getActiveMock());
  const [remainingSec, setRemainingSec] = useState<number>(() => {
    const saved = getActiveMock();
    if (!saved) return 0;
    return Math.max(0, Math.floor((saved.endsAtMs - Date.now()) / 1000));
  });
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [submitModalOpen, setSubmitModalOpen] = useState(false);
  const [abandonModalOpen, setAbandonModalOpen] = useState(false);
  const [submittingMock, setSubmittingMock] = useState(false);
  const autoSubmittedRef = useRef(false);

  // Result View (shared by just-submitted mock & history detail)
  const [mockResult, setMockResult] = useState<MockResultOut | null>(null);
  const [resultReviewFilter, setResultReviewFilter] = useState<'all' | 'wrong' | 'skipped' | 'correct'>('all');
  const [convertedResultPyqIds, setConvertedResultPyqIds] = useState<Set<number>>(() => new Set());

  // Sync ?paper=... into mockPaper when navigating to /pyqs/mock?paper=...
  useEffect(() => {
    const urlPaper = searchParams.get('paper');
    if (isMockPath && urlPaper) {
      setMockPaper(urlPaper);
      setMockMode('pyq_paper');
      setMockResult(null);
    }
  }, [isMockPath, searchParams]);

  // Persist active mock session changes to localStorage
  useEffect(() => {
    setActiveMock(session);
  }, [session]);

  const handleSubmitMock = useCallback(
    async (currentSession: PersistedMockSession) => {
      if (submittingMock) return;
      setSubmittingMock(true);
      setMockError(null);
      setSubmitModalOpen(false);

      const elapsedSec = Math.max(
        1,
        Math.min(
          currentSession.duration_sec,
          Math.floor((Date.now() - currentSession.startedAtMs) / 1000)
        )
      );

      const payload: MockSubmitIn = {
        mode: currentSession.mode,
        paper_code: currentSession.paper_code,
        year: currentSession.year,
        refs: currentSession.questions.map((q) => q.ref),
        answers: currentSession.answers,
        duration_sec: elapsedSec,
      };

      try {
        const result = await api<MockResultOut>('/mocks/submit', {
          method: 'POST',
          body: payload,
        });
        setSession(null);
        setActiveMock(null);
        setMockResult(result);
        setResultReviewFilter('all');
        autoSubmittedRef.current = false;
      } catch (err) {
        setMockError(err instanceof Error ? err.message : 'Failed to submit mock');
        autoSubmittedRef.current = false;
      } finally {
        setSubmittingMock(false);
      }
    },
    [submittingMock]
  );

  // Countdown ticker for active mock
  useEffect(() => {
    if (!session) return;
    const tick = () => {
      const left = Math.max(0, Math.floor((session.endsAtMs - Date.now()) / 1000));
      setRemainingSec(left);
      if (left <= 0 && !autoSubmittedRef.current) {
        autoSubmittedRef.current = true;
        void handleSubmitMock(session);
      }
    };
    tick();
    const id = window.setInterval(tick, 1000);
    return () => window.clearInterval(id);
  }, [session, handleSubmitMock]);

  const handleStartMock = async () => {
    setStartingMock(true);
    setMockError(null);
    setMockResult(null);
    autoSubmittedRef.current = false;

    const payload: MockStartIn = {
      mode: mockMode,
      paper_code: mockMode === 'ca_drill' ? null : mockPaper || null,
      year: mockMode === 'pyq_paper' && mockYear ? Number(mockYear) : null,
      topic_id: mockMode === 'topic_drill' && mockTopicId ? mockTopicId : null,
      count: mockCount,
    };

    try {
      const data = await api<MockStartOut>('/mocks/start', {
        method: 'POST',
        body: payload,
      });
      const now = Date.now();
      const newSession: PersistedMockSession = {
        mode: mockMode,
        paper_code: data.paper_code,
        year: data.year,
        duration_sec: data.duration_sec,
        full_paper: data.full_paper,
        negative_marking: data.negative_marking,
        questions: data.questions,
        answers: {},
        currentIndex: 0,
        startedAtMs: now,
        endsAtMs: now + data.duration_sec * 1000,
      };
      setSession(newSession);
      setRemainingSec(data.duration_sec);
    } catch (err) {
      setMockError(err instanceof Error ? err.message : 'Unable to start mock');
    } finally {
      setStartingMock(false);
    }
  };

  const updateCurrentMockAnswer = (updater: (prev: MockAnswerIn) => MockAnswerIn) => {
    setSession((prev) => {
      if (!prev) return prev;
      const q = prev.questions[prev.currentIndex];
      if (!q) return prev;
      const existing: MockAnswerIn = prev.answers[q.ref] ?? { selected: null, marked: false };
      return {
        ...prev,
        answers: {
          ...prev.answers,
          [q.ref]: updater(existing),
        },
      };
    });
  };

  // =========================================================================
  // HISTORY TAB STATE
  // =========================================================================
  const [historyList, setHistoryList] = useState<MockListItemOut[]>([]);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState<string | null>(null);
  const [loadingDetailId, setLoadingDetailId] = useState<number | null>(null);

  const loadHistory = useCallback(async () => {
    setHistoryLoading(true);
    setHistoryError(null);
    try {
      const rows = await api<MockListItemOut[]>('/mocks');
      setHistoryList(rows);
    } catch (err) {
      setHistoryError(err instanceof Error ? err.message : 'Failed to load mock history');
    } finally {
      setHistoryLoading(false);
    }
  }, []);

  useEffect(() => {
    if (activeTab === 'history') {
      void loadHistory();
    }
  }, [activeTab, loadHistory]);

  const openHistoryAttempt = async (attemptId: number) => {
    setLoadingDetailId(attemptId);
    setHistoryError(null);
    try {
      const detail = await api<MockResultOut>(`/mocks/${attemptId}`);
      setMockResult(detail);
      setResultReviewFilter('all');
    } catch (err) {
      setHistoryError(err instanceof Error ? err.message : 'Failed to load attempt breakdown');
    } finally {
      setLoadingDetailId(null);
    }
  };

  const switchTab = (tab: PyqTab) => {
    setActiveTab(tab);
    if (tab !== 'mock' && isMockPath) {
      navigate('/pyqs', { replace: true });
    }
    if (tab !== 'history') {
      // Keep mockResult only on mock tab if user just finished a mock
      if (tab === 'practice') setMockResult(null);
    } else {
      setMockResult(null);
    }
  };

  // Paper list from exam config fallback to meta
  const paperOptions = useMemo(() => {
    const written = (exam?.config?.papers ?? []).filter((p) => p.is_written !== false);
    if (written.length > 0) {
      return written.map((p) => ({ code: p.code, label: `${formatPaperCode(p.code)}: ${p.title}` }));
    }
    return meta.papers.map((p) => ({
      code: p.paper_code,
      label: `${formatPaperCode(p.paper_code)} (${p.count})`,
    }));
  }, [exam, meta.papers]);

  // Helper to render Result View (used in Mock tab and History detail)
  const renderResultView = (result: MockResultOut, onBackLabel: string, onBack: () => void) => {
    const filteredReview = result.review.filter((item) => {
      if (resultReviewFilter === 'wrong') return item.is_correct === false;
      if (resultReviewFilter === 'skipped') return item.selected === null;
      if (resultReviewFilter === 'correct') return item.is_correct === true;
      return true;
    });

    return (
      <div className="space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-lg sm:text-xl font-bold text-stone-900 dark:text-stone-50">
              Mock Result &amp; Analysis
            </h2>
            <p className="text-xs text-stone-500 dark:text-stone-400">
              {result.mode.replace('_', ' ').toUpperCase()}
              {result.paper_code ? ` · ${formatPaperCode(result.paper_code)}` : ''}
              {result.year ? ` · ${result.year}` : ''} · {formatDurationSec(result.duration_sec)} ·{' '}
              {formatDateTimeShort(result.created_at)}
            </p>
          </div>
          <button
            type="button"
            onClick={onBack}
            className="min-h-[40px] px-4 rounded-xl text-xs font-semibold border border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-900 text-stone-700 dark:text-stone-200 hover:bg-stone-100 dark:hover:bg-stone-800"
          >
            {onBackLabel}
          </button>
        </div>

        {/* Net Score Hero + 4 Stat Boxes */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-4">
          <div className="md:col-span-5 rounded-2xl bg-teal-700 text-white p-5 flex flex-col justify-between shadow-sm">
            <div className="text-xs font-semibold uppercase tracking-wider text-teal-100">
              Net Score (−{result.negative_marking} negative)
            </div>
            <div className="my-2 flex items-baseline gap-2">
              <span className="text-4xl font-bold tracking-tight">
                {result.net_score.toFixed(2)}
              </span>
              <span className="text-lg text-teal-100">/ {result.max_marks}</span>
            </div>
            <div className="text-sm font-medium text-teal-50">
              {result.percentage.toFixed(1)}% overall
            </div>
          </div>

          <div className="md:col-span-7 grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-4">
              <div className="text-xs text-stone-500 dark:text-stone-400">Attempted</div>
              <div className="text-2xl font-bold text-stone-900 dark:text-stone-100 mt-1">
                {result.attempted}
              </div>
              <div className="text-[11px] text-stone-400">of {result.total_questions}</div>
            </div>
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-emerald-200/80 dark:border-emerald-900 p-4">
              <div className="text-xs text-emerald-700 dark:text-emerald-400">Correct</div>
              <div className="text-2xl font-bold text-emerald-700 dark:text-emerald-300 mt-1">
                {result.correct}
              </div>
              <div className="text-[11px] text-emerald-600/80">+{result.correct.toFixed(2)}</div>
            </div>
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-rose-200/80 dark:border-rose-900 p-4">
              <div className="text-xs text-rose-700 dark:text-rose-400">Wrong</div>
              <div className="text-2xl font-bold text-rose-700 dark:text-rose-300 mt-1">
                {result.wrong}
              </div>
              <div className="text-[11px] text-rose-600/80">
                −{(result.wrong * result.negative_marking).toFixed(2)}
              </div>
            </div>
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-4">
              <div className="text-xs text-stone-500 dark:text-stone-400">Skipped</div>
              <div className="text-2xl font-bold text-stone-700 dark:text-stone-200 mt-1">
                {result.skipped}
              </div>
              <div className="text-[11px] text-stone-400">0.00 penalty</div>
            </div>
          </div>
        </div>

        {/* Sectional Qualifying Table */}
        {result.sectional.length > 0 && (
          <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h3 className="text-base font-bold text-stone-900 dark:text-stone-100">
                Sectional Qualifying Check
              </h3>
              <span className="text-xs text-stone-500 dark:text-stone-400">
                Your category: <strong className="text-teal-700 dark:text-teal-400">{category}</strong>
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-sm border-collapse">
                <thead>
                  <tr className="border-b border-stone-200 dark:border-stone-800 text-xs uppercase text-stone-500 dark:text-stone-400">
                    <th className="text-left py-2 px-3">Category</th>
                    <th className="text-right py-2 px-3">Required %</th>
                    <th className="text-right py-2 px-3">Required Marks</th>
                    <th className="text-right py-2 px-3">Your %</th>
                    <th className="text-right py-2 px-3">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {result.sectional.map((row) => {
                    const isMine = row.category === category;
                    return (
                      <tr
                        key={row.category}
                        className={`border-b border-stone-100 dark:border-stone-800/80 ${
                          isMine
                            ? 'bg-teal-50/70 dark:bg-teal-950/40 font-semibold'
                            : ''
                        }`}
                      >
                        <td className="py-2.5 px-3">
                          {row.category}
                          {isMine && (
                            <span className="ml-2 text-[10px] uppercase px-1.5 py-0.5 rounded bg-teal-700 text-white">
                              You
                            </span>
                          )}
                        </td>
                        <td className="py-2.5 px-3 text-right">{row.required_pct}%</td>
                        <td className="py-2.5 px-3 text-right font-mono">
                          {row.required_marks.toFixed(2)}
                        </td>
                        <td className="py-2.5 px-3 text-right font-mono">
                          {row.pct.toFixed(1)}%
                        </td>
                        <td className="py-2.5 px-3 text-right">
                          <span
                            className={`inline-flex px-2 py-0.5 rounded-full text-xs font-semibold ${
                              row.passed
                                ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
                                : 'bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300'
                            }`}
                          >
                            {row.passed ? 'Pass' : 'Fail'}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {/* Section & Topic Breakdown Bars */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {result.section_breakdown.length > 0 && (
            <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 space-y-3">
              <h3 className="text-base font-bold text-stone-900 dark:text-stone-100">
                Section Accuracy
              </h3>
              <div className="space-y-3">
                {result.section_breakdown.map((sb) => (
                  <div key={sb.section} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold text-stone-800 dark:text-stone-200 truncate pr-2">
                        {sb.section}
                      </span>
                      <span className="shrink-0 font-mono text-stone-600 dark:text-stone-300">
                        {sb.accuracy_pct}% · Net {sb.net_score.toFixed(2)} ({sb.correct}R/{sb.wrong}W/{sb.skipped}S)
                      </span>
                    </div>
                    <div className="h-2 rounded-full bg-stone-200 dark:bg-stone-800 overflow-hidden">
                      <div
                        className="h-full rounded-full bg-teal-600 dark:bg-teal-400"
                        style={{ width: `${Math.min(100, sb.accuracy_pct)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}

          {result.topic_breakdown.length > 0 && (
            <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 space-y-3">
              <h3 className="text-base font-bold text-stone-900 dark:text-stone-100">
                Topic Accuracy (Weakest First)
              </h3>
              <div className="space-y-3 max-h-64 overflow-y-auto pr-1">
                {result.topic_breakdown.map((tb) => (
                  <div key={tb.topic_id} className="space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold text-stone-800 dark:text-stone-200 truncate pr-2">
                        {tb.topic_title}
                      </span>
                      <span className="shrink-0 font-mono text-stone-600 dark:text-stone-300">
                        {tb.accuracy_pct}% ({tb.correct}/{tb.total})
                      </span>
                    </div>
                    <div className="h-2 rounded-full bg-stone-200 dark:bg-stone-800 overflow-hidden">
                      <div
                        className={`h-full rounded-full ${
                          tb.accuracy_pct >= 70
                            ? 'bg-emerald-500'
                            : tb.accuracy_pct >= 40
                              ? 'bg-amber-500'
                              : 'bg-rose-500'
                        }`}
                        style={{ width: `${Math.min(100, tb.accuracy_pct)}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}
        </div>

        {/* Full Answer Review */}
        <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-base font-bold text-stone-900 dark:text-stone-100">
              Answer Review ({filteredReview.length})
            </h3>
            <div className="flex items-center gap-1.5 flex-wrap">
              {(['all', 'wrong', 'skipped', 'correct'] as const).map((f) => (
                <button
                  key={f}
                  type="button"
                  onClick={() => setResultReviewFilter(f)}
                  className={`min-h-[34px] px-3 rounded-lg text-xs font-semibold capitalize border transition-colors ${
                    resultReviewFilter === f
                      ? 'bg-teal-700 text-white border-teal-700'
                      : 'bg-cream-50 dark:bg-stone-800 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-300'
                  }`}
                >
                  {f}
                </button>
              ))}
            </div>
          </div>

          <div className="space-y-4">
            {filteredReview.map((item, idx) => {
              const converted = item.pyq_id !== null && convertedResultPyqIds.has(item.pyq_id);
              return (
                <div
                  key={`${item.ref}-${idx}`}
                  className="rounded-xl border border-stone-200 dark:border-stone-800 p-4 space-y-3 bg-cream-50/40 dark:bg-stone-800/30"
                >
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-1.5 text-xs">
                      <span
                        className={`px-2 py-0.5 rounded-full font-semibold ${
                          item.is_correct === true
                            ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
                            : item.is_correct === false
                              ? 'bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300'
                              : 'bg-stone-200 text-stone-700 dark:bg-stone-700 dark:text-stone-200'
                        }`}
                      >
                        {item.is_correct === true
                          ? 'Correct'
                          : item.is_correct === false
                            ? 'Wrong'
                            : 'Skipped'}
                      </span>
                      {item.subject && (
                        <span className="text-stone-500 dark:text-stone-400">{item.subject}</span>
                      )}
                      {item.topic_title && (
                        <span className="text-stone-400">· {item.topic_title}</span>
                      )}
                    </div>

                    {item.pyq_id !== null && (
                      <button
                        type="button"
                        disabled={converted || convertingId === item.pyq_id}
                        onClick={() => {
                          if (item.pyq_id !== null) void handleSendPyqToCard(item.pyq_id);
                        }}
                        className={`min-h-[34px] px-3 rounded-lg text-xs font-semibold transition-colors ${
                          converted
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950/50 dark:text-emerald-300 dark:border-emerald-800'
                            : item.is_correct === false
                              ? 'bg-amber-600 hover:bg-amber-700 text-white'
                              : 'border border-teal-600 text-teal-800 dark:text-teal-300 hover:bg-teal-50 dark:hover:bg-teal-950/40'
                        }`}
                      >
                        {converted
                          ? 'In Flashcards ✓'
                          : convertingId === item.pyq_id
                            ? 'Sending…'
                            : 'Send to Flashcards'}
                      </button>
                    )}
                  </div>

                  <p className="text-sm font-medium text-stone-900 dark:text-stone-100 whitespace-pre-wrap">
                    {item.question_text}
                  </p>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                    {item.options.map((opt, oIdx) => {
                      const isRight = oIdx === item.correct_option_index;
                      const isPicked = oIdx === item.selected;
                      let cls =
                        'border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-900 text-stone-600 dark:text-stone-300';
                      if (isRight) {
                        cls =
                          'border-emerald-500 bg-emerald-50 dark:bg-emerald-950/50 text-emerald-900 dark:text-emerald-100 font-semibold';
                      } else if (isPicked && !isRight) {
                        cls =
                          'border-rose-500 bg-rose-50 dark:bg-rose-950/50 text-rose-900 dark:text-rose-100 font-semibold';
                      }
                      return (
                        <div key={oIdx} className={`px-3 py-2 rounded-lg border ${cls}`}>
                          <span className="font-bold mr-1.5">{LETTERS[oIdx]}.</span>
                          {opt}
                        </div>
                      );
                    })}
                  </div>

                  {item.explanation && (
                    <p className="text-xs leading-relaxed text-stone-600 dark:text-stone-300 bg-white dark:bg-stone-900 p-3 rounded-lg border border-stone-200/70 dark:border-stone-800">
                      <strong className="text-stone-800 dark:text-stone-100">Explanation: </strong>
                      {item.explanation}
                    </p>
                  )}
                </div>
              );
            })}
          </div>
        </section>
      </div>
    );
  };

  return (
    <div className="space-y-5">
      {/* Header + 3 Tabs */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-stone-900 dark:text-stone-50">
            PYQs &amp; Timed Mocks
          </h1>
          <p className="text-xs sm:text-sm text-stone-500 dark:text-stone-400">
            {meta.total} previous year questions indexed · −{exam?.negative_marking ?? 0.25}{' '}
            negative marking
          </p>
        </div>

        <div className="flex items-center gap-2 self-start">
          <div className="inline-flex rounded-xl bg-stone-200/70 dark:bg-stone-800 p-1">
            {(
              [
                { id: 'practice', label: 'Practice' },
                { id: 'mock', label: session ? 'Mock (Live)' : 'Mock' },
                { id: 'history', label: 'History' },
              ] as const
            ).map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => switchTab(tab.id)}
                className={`min-h-[38px] px-4 rounded-lg text-xs sm:text-sm font-semibold transition-all ${
                  activeTab === tab.id
                    ? 'bg-white dark:bg-stone-900 text-teal-800 dark:text-teal-300 shadow-sm'
                    : 'text-stone-600 dark:text-stone-400 hover:text-stone-900 dark:hover:text-stone-100'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
          <InfoTip
            title="Practice, Mock & History"
            align="right"
            text="Practice lets you study PYQs untimed with instant explanations. Mock runs a timed exam simulator with −0.25 negative marking and sectional cutoffs. History stores past scorecards."
          />
        </div>
      </div>

      {/* ===================================================================== */}
      {/* PRACTICE TAB                                                          */}
      {/* ===================================================================== */}
      {activeTab === 'practice' && (
        <div className="space-y-4">
          {/* Filters */}
          <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-4 space-y-3 shadow-sm">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
              <select
                aria-label="Paper"
                value={filterPaper}
                onChange={(e) =>
                  updatePracticeFilter({
                    paper: e.target.value || null,
                    subject: null,
                    topic: null,
                  })
                }
                className="min-h-[40px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs font-medium text-stone-800 dark:text-stone-200 focus:outline-none focus:ring-2 focus:ring-teal-600"
              >
                <option value="">All Papers</option>
                {paperOptions.map((p) => (
                  <option key={p.code} value={p.code}>
                    {p.label}
                  </option>
                ))}
              </select>

              <select
                aria-label="Subject"
                value={filterSubject}
                onChange={(e) =>
                  updatePracticeFilter({ subject: e.target.value || null, topic: null })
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
                aria-label="Topic"
                value={filterTopic}
                onChange={(e) => updatePracticeFilter({ topic: e.target.value || null })}
                className="min-h-[40px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs font-medium text-stone-800 dark:text-stone-200 focus:outline-none focus:ring-2 focus:ring-teal-600"
              >
                <option value="">All Topics</option>
                {topicNodes.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.title}
                  </option>
                ))}
              </select>

              <div className="flex items-center gap-2">
                <select
                  aria-label="Year"
                  value={filterYear}
                  onChange={(e) => updatePracticeFilter({ year: e.target.value || null })}
                  className="flex-1 min-h-[40px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs font-medium text-stone-800 dark:text-stone-200 focus:outline-none focus:ring-2 focus:ring-teal-600"
                >
                  <option value="">All Years</option>
                  {meta.years.map((y) => (
                    <option key={y} value={String(y)}>
                      {y}
                    </option>
                  ))}
                </select>

                <button
                  type="button"
                  onClick={() =>
                    updatePracticeFilter({ bookmarked: filterBookmarked ? null : '1' })
                  }
                  className={`min-h-[40px] px-3 rounded-xl text-xs font-semibold border transition-colors shrink-0 ${
                    filterBookmarked
                      ? 'bg-amber-600 text-white border-amber-600'
                      : 'bg-cream-50 dark:bg-stone-800 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-300'
                  }`}
                >
                  Saved
                </button>
              </div>
            </div>
          </div>

          {pyqError && (
            <div className="rounded-xl p-4 bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-800 text-sm text-rose-800 dark:text-rose-200">
              {pyqError}
            </div>
          )}

          {pyqLoading ? (
            <div className="h-72 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 animate-pulse" />
          ) : !currentPyq ? (
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-8 text-center space-y-3">
              <p className="text-sm font-medium text-stone-600 dark:text-stone-300">
                No PYQs match the selected filters.
              </p>
              <button
                type="button"
                onClick={() => setSearchParams({}, { replace: true })}
                className="min-h-[40px] px-4 rounded-xl text-xs font-semibold bg-teal-700 text-white"
              >
                Clear Filters
              </button>
            </div>
          ) : (
            <div className="max-w-3xl mx-auto space-y-4">
              <div className="flex items-center justify-between text-xs text-stone-500 dark:text-stone-400 px-1">
                <span>
                  Question <strong>{practiceIdx + 1}</strong> of <strong>{pyqs.length}</strong>
                </span>
                <span className="hidden sm:inline">Shortcuts: ←/→ navigate · B bookmark</span>
              </div>

              <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 shadow-sm overflow-hidden">
                <div className="flex items-center justify-between gap-2 px-5 py-3 border-b border-stone-100 dark:border-stone-800 bg-cream-50/70 dark:bg-stone-900/60">
                  <div className="flex flex-wrap items-center gap-1.5 text-xs">
                    <span className="px-2 py-0.5 rounded-md font-bold bg-stone-800 text-white dark:bg-stone-100 dark:text-stone-900">
                      {currentPyq.year}
                    </span>
                    <span className="px-2 py-0.5 rounded-md font-semibold bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300">
                      {formatPaperCode(currentPyq.paper_code)}
                    </span>
                    {currentPyq.subject && (
                      <span className="text-stone-600 dark:text-stone-300 font-medium">
                        {currentPyq.subject}
                      </span>
                    )}
                    {currentPyq.topic_title && (
                      <span className="text-stone-400 truncate max-w-[220px]">
                        · {currentPyq.topic_title}
                      </span>
                    )}
                  </div>

                  <button
                    type="button"
                    onClick={() => {
                      void handleTogglePyqBookmark();
                    }}
                    title="Bookmark PYQ (B)"
                    className={`min-w-[40px] min-h-[40px] inline-flex items-center justify-center rounded-lg transition-colors ${
                      currentPyq.is_bookmarked
                        ? 'text-amber-600 bg-amber-50 dark:text-amber-400 dark:bg-amber-950/40'
                        : 'text-stone-400 hover:text-stone-700 dark:hover:text-stone-200'
                    }`}
                  >
                    <svg
                      className="w-5 h-5"
                      viewBox="0 0 24 24"
                      fill={currentPyq.is_bookmarked ? 'currentColor' : 'none'}
                      stroke="currentColor"
                      strokeWidth="2"
                    >
                      <path
                        d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    </svg>
                  </button>
                </div>

                <div className="p-5 sm:p-6 space-y-5">
                  <p className="text-base sm:text-lg font-medium text-stone-900 dark:text-stone-100 leading-relaxed whitespace-pre-wrap">
                    {currentPyq.question_text}
                  </p>

                  <div className="space-y-2.5">
                    {currentPyq.options.map((opt, idx) => {
                      const isSelected = practiceSelected === idx;
                      const isRight = idx === currentPyq.correct_option_index;
                      let cls =
                        'bg-white dark:bg-stone-900 border-stone-200 dark:border-stone-700 text-stone-800 dark:text-stone-200 hover:border-teal-500';
                      if (practiceRevealed) {
                        if (isRight) {
                          cls =
                            'bg-emerald-50 dark:bg-emerald-950/50 border-emerald-500 text-emerald-950 dark:text-emerald-100';
                        } else if (isSelected && !isRight) {
                          cls =
                            'bg-rose-50 dark:bg-rose-950/50 border-rose-500 text-rose-950 dark:text-rose-100';
                        } else {
                          cls =
                            'bg-stone-50/50 dark:bg-stone-900/40 border-stone-200/70 dark:border-stone-800 text-stone-500 dark:text-stone-400';
                        }
                      }

                      return (
                        <button
                          key={idx}
                          type="button"
                          disabled={practiceRevealed}
                          onClick={() => {
                            setPracticeSelected(idx);
                            setPracticeRevealed(true);
                          }}
                          className={`w-full min-h-[48px] text-left px-4 py-3 rounded-xl border flex items-start gap-3 transition-all ${cls}`}
                        >
                          <span
                            className={`shrink-0 w-6 h-6 rounded-full text-xs font-bold inline-flex items-center justify-center mt-0.5 ${
                              practiceRevealed && isRight
                                ? 'bg-emerald-600 text-white'
                                : practiceRevealed && isSelected && !isRight
                                  ? 'bg-rose-600 text-white'
                                  : 'bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300'
                            }`}
                          >
                            {LETTERS[idx]}
                          </span>
                          <span className="text-sm sm:text-base leading-snug">{opt}</span>
                        </button>
                      );
                    })}
                  </div>

                  {!practiceRevealed ? (
                    <button
                      type="button"
                      onClick={() => setPracticeRevealed(true)}
                      className="w-full min-h-[44px] rounded-xl font-semibold text-sm border border-teal-600 text-teal-800 dark:text-teal-300 hover:bg-teal-50 dark:hover:bg-teal-950/40 transition-colors"
                    >
                      Reveal Answer &amp; Explanation
                    </button>
                  ) : (
                    <div className="space-y-3 pt-2 border-t border-stone-200 dark:border-stone-800">
                      {currentPyq.explanation && (
                        <div className="rounded-xl bg-cream-100 dark:bg-stone-800/70 p-4 border border-stone-200/70 dark:border-stone-700/70 text-sm text-stone-800 dark:text-stone-200 leading-relaxed">
                          <div className="text-[11px] font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400 mb-1">
                            Explanation
                          </div>
                          {currentPyq.explanation}
                        </div>
                      )}

                      {currentPyq.source_note && (
                        <div className="text-xs text-stone-500 dark:text-stone-400">
                          <strong>Source note:</strong> {currentPyq.source_note}
                        </div>
                      )}

                      {/* Prominent one-tap Send to Flashcards */}
                      {(() => {
                        const gotWrong =
                          practiceSelected !== null &&
                          practiceSelected !== currentPyq.correct_option_index;
                        const highlight = gotWrong || currentPyq.is_bookmarked;
                        const alreadyConverted = Boolean(currentPyq.converted_card_id);
                        return (
                          <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                            <span className="text-xs text-stone-500 dark:text-stone-400">
                              {gotWrong
                                ? 'Missed this PYQ? Convert it into an FSRS flashcard.'
                                : 'Turn this question into a spaced-repetition flashcard.'}
                            </span>
                            <div className="inline-flex items-center gap-1.5">
                              <button
                                type="button"
                                disabled={alreadyConverted || convertingId === currentPyq.id}
                                onClick={() => {
                                  void handleSendPyqToCard(currentPyq.id);
                                }}
                                className={`min-h-[42px] px-4 rounded-xl text-xs font-semibold transition-colors ${
                                  alreadyConverted
                                    ? 'bg-emerald-50 text-emerald-700 border border-emerald-200 dark:bg-emerald-950/50 dark:text-emerald-300 dark:border-emerald-800'
                                    : highlight
                                      ? 'bg-amber-600 hover:bg-amber-700 text-white shadow-sm'
                                      : 'bg-teal-700 hover:bg-teal-800 text-white'
                                }`}
                              >
                                {alreadyConverted
                                  ? 'In Flashcards ✓'
                                  : convertingId === currentPyq.id
                                    ? 'Converting…'
                                    : 'Send to Flashcards'}
                              </button>
                              <InfoTip
                                title="Send to Flashcards"
                                align="right"
                                text="Creates a published FSRS MCQ flashcard linked to this PYQ so spaced repetition brings it back automatically before exam day."
                              />
                            </div>
                          </div>
                        );
                      })()}
                    </div>
                  )}
                </div>
              </div>

              {/* Prev / Next Navigation */}
              <div className="flex items-center justify-between gap-3">
                <button
                  type="button"
                  disabled={practiceIdx <= 0}
                  onClick={() => goPracticeTo(practiceIdx - 1)}
                  className="min-h-[44px] px-5 rounded-xl text-sm font-semibold border border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-900 text-stone-800 dark:text-stone-100 hover:bg-stone-50 dark:hover:bg-stone-800 disabled:opacity-40"
                >
                  ← Previous
                </button>
                <button
                  type="button"
                  disabled={practiceIdx >= pyqs.length - 1}
                  onClick={() => goPracticeTo(practiceIdx + 1)}
                  className="min-h-[44px] px-5 rounded-xl text-sm font-semibold bg-teal-700 hover:bg-teal-800 text-white disabled:opacity-40"
                >
                  Next →
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ===================================================================== */}
      {/* MOCK TAB                                                              */}
      {/* ===================================================================== */}
      {activeTab === 'mock' && (
        <div>
          {mockError && (
            <div className="mb-4 rounded-xl p-4 bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-800 text-sm text-rose-800 dark:text-rose-200">
              {mockError}
            </div>
          )}

          {mockResult ? (
            renderResultView(mockResult, 'Start Another Mock', () => setMockResult(null))
          ) : session ? (
            /* ACTIVE MOCK RUNNER */
            (() => {
              const q = session.questions[session.currentIndex];
              const ans = q ? (session.answers[q.ref] ?? { selected: null, marked: false }) : { selected: null, marked: false };
              const answeredCount = session.questions.filter(
                (item) => session.answers[item.ref]?.selected !== null && session.answers[item.ref]?.selected !== undefined
              ).length;
              const markedCount = session.questions.filter(
                (item) => session.answers[item.ref]?.marked
              ).length;
              const lowTime = remainingSec <= 120;

              return (
                <div className="space-y-4">
                  {/* Top Timer & Action Bar */}
                  <div className="sticky top-14 md:top-0 z-20 rounded-2xl bg-white/95 dark:bg-stone-900/95 backdrop-blur-md border border-stone-200 dark:border-stone-800 px-4 py-3 flex flex-wrap items-center justify-between gap-3 shadow-sm">
                    <div className="flex items-center gap-3">
                      <span
                        className={`font-mono text-lg sm:text-xl font-bold px-3 py-1 rounded-xl border ${
                          lowTime
                            ? 'bg-rose-50 text-rose-700 border-rose-300 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-700 animate-pulse'
                            : 'bg-cream-100 text-stone-900 border-stone-200 dark:bg-stone-800 dark:text-stone-100 dark:border-stone-700'
                        }`}
                      >
                        {formatDurationSec(remainingSec)}
                      </span>
                      <div className="text-xs text-stone-500 dark:text-stone-400">
                        <div>
                          Q <strong>{session.currentIndex + 1}</strong> / {session.questions.length}
                        </div>
                        <div>
                          {answeredCount} answered · {markedCount} marked
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center gap-2">
                      <button
                        type="button"
                        onClick={() => setPaletteOpen((o) => !o)}
                        className="md:hidden min-h-[40px] px-3 rounded-xl text-xs font-semibold border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-stone-700 dark:text-stone-200"
                      >
                        Palette
                      </button>
                      <button
                        type="button"
                        onClick={() => setAbandonModalOpen(true)}
                        className="min-h-[40px] px-3 rounded-xl text-xs font-medium text-stone-500 hover:text-rose-600"
                      >
                        Exit
                      </button>
                      <button
                        type="button"
                        disabled={submittingMock}
                        onClick={() => setSubmitModalOpen(true)}
                        className="min-h-[40px] px-4 rounded-xl text-xs sm:text-sm font-semibold bg-teal-700 hover:bg-teal-800 text-white"
                      >
                        {submittingMock ? 'Submitting…' : 'Submit Mock'}
                      </button>
                    </div>
                  </div>

                  {/* Mobile Collapsible Palette */}
                  {paletteOpen && (
                    <div className="md:hidden rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-4 space-y-3">
                      <div className="text-xs font-bold text-stone-700 dark:text-stone-200">
                        Question Palette
                      </div>
                      <div className="grid grid-cols-7 sm:grid-cols-10 gap-2">
                        {session.questions.map((item, idx) => {
                          const st = session.answers[item.ref];
                          const isCurrent = idx === session.currentIndex;
                          const isMarked = Boolean(st?.marked);
                          const isAnswered = st?.selected !== null && st?.selected !== undefined;
                          let cls =
                            'bg-stone-100 text-stone-700 dark:bg-stone-800 dark:text-stone-300';
                          if (isMarked) {
                            cls =
                              'bg-purple-600 text-white';
                          } else if (isAnswered) {
                            cls =
                              'bg-emerald-600 text-white';
                          }
                          return (
                            <button
                              key={item.ref}
                              type="button"
                              onClick={() => {
                                setSession((prev) =>
                                  prev ? { ...prev, currentIndex: idx } : prev
                                );
                                setPaletteOpen(false);
                              }}
                              className={`relative h-10 rounded-lg text-xs font-bold ${cls} ${
                                isCurrent ? 'ring-2 ring-offset-2 ring-teal-600 dark:ring-offset-stone-900' : ''
                              }`}
                            >
                              {idx + 1}
                              {isMarked && isAnswered && (
                                <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-emerald-300" />
                              )}
                            </button>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* Question + Desktop Side Palette */}
                  <div className="grid grid-cols-1 md:grid-cols-12 gap-5 items-start">
                    <div className="md:col-span-8 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 sm:p-6 space-y-5 shadow-sm">
                      {q && (
                        <>
                          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                            <div className="flex items-center gap-2">
                              <span className="font-bold text-teal-700 dark:text-teal-400">
                                Question {session.currentIndex + 1}
                              </span>
                              {q.subject && (
                                <span className="px-2 py-0.5 rounded bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300">
                                  {q.subject}
                                </span>
                              )}
                              {q.topic_title && (
                                <span className="text-stone-400">{q.topic_title}</span>
                              )}
                            </div>
                            {ans.marked && (
                              <span className="px-2 py-0.5 rounded-full bg-purple-100 text-purple-800 dark:bg-purple-950 dark:text-purple-200 font-semibold">
                                Marked for Review
                              </span>
                            )}
                          </div>

                          <p className="text-base sm:text-lg font-medium text-stone-900 dark:text-stone-100 leading-relaxed whitespace-pre-wrap">
                            {q.question_text}
                          </p>

                          <div className="space-y-2.5">
                            {q.options.map((opt, oIdx) => {
                              const picked = ans.selected === oIdx;
                              return (
                                <button
                                  key={oIdx}
                                  type="button"
                                  onClick={() =>
                                    updateCurrentMockAnswer((prev) => ({
                                      ...prev,
                                      selected: oIdx,
                                    }))
                                  }
                                  className={`w-full min-h-[48px] text-left px-4 py-3 rounded-xl border flex items-start gap-3 transition-all ${
                                    picked
                                      ? 'bg-teal-50 dark:bg-teal-950/50 border-teal-600 dark:border-teal-400 text-teal-950 dark:text-teal-50 ring-1 ring-teal-600'
                                      : 'bg-white dark:bg-stone-900 border-stone-200 dark:border-stone-700 text-stone-800 dark:text-stone-200 hover:border-teal-400'
                                  }`}
                                >
                                  <span
                                    className={`shrink-0 w-6 h-6 rounded-full text-xs font-bold inline-flex items-center justify-center mt-0.5 ${
                                      picked
                                        ? 'bg-teal-700 text-white'
                                        : 'bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300'
                                    }`}
                                  >
                                    {LETTERS[oIdx]}
                                  </span>
                                  <span className="text-sm sm:text-base leading-snug">{opt}</span>
                                </button>
                              );
                            })}
                          </div>

                          {/* Runner Action Buttons */}
                          <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-stone-100 dark:border-stone-800">
                            <div className="flex items-center gap-2">
                              <button
                                type="button"
                                onClick={() =>
                                  updateCurrentMockAnswer((prev) => ({
                                    ...prev,
                                    marked: !prev.marked,
                                  }))
                                }
                                className={`min-h-[42px] px-3.5 rounded-xl text-xs font-semibold border transition-colors ${
                                  ans.marked
                                    ? 'bg-purple-600 text-white border-purple-600'
                                    : 'border-purple-300 dark:border-purple-800 text-purple-700 dark:text-purple-300 hover:bg-purple-50 dark:hover:bg-purple-950/40'
                                }`}
                              >
                                {ans.marked ? 'Unmark Review' : 'Mark for Review'}
                              </button>

                              <button
                                type="button"
                                disabled={ans.selected === null}
                                onClick={() =>
                                  updateCurrentMockAnswer((prev) => ({
                                    ...prev,
                                    selected: null,
                                  }))
                                }
                                className="min-h-[42px] px-3.5 rounded-xl text-xs font-semibold border border-stone-200 dark:border-stone-700 text-stone-600 dark:text-stone-300 hover:bg-stone-100 dark:hover:bg-stone-800 disabled:opacity-40"
                              >
                                Clear
                              </button>
                            </div>

                            <div className="flex items-center gap-2">
                              <button
                                type="button"
                                disabled={session.currentIndex <= 0}
                                onClick={() =>
                                  setSession((prev) =>
                                    prev
                                      ? { ...prev, currentIndex: Math.max(0, prev.currentIndex - 1) }
                                      : prev
                                  )
                                }
                                className="min-h-[42px] px-4 rounded-xl text-xs font-semibold border border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200 disabled:opacity-40"
                              >
                                ← Prev
                              </button>
                              <button
                                type="button"
                                disabled={session.currentIndex >= session.questions.length - 1}
                                onClick={() =>
                                  setSession((prev) =>
                                    prev
                                      ? {
                                          ...prev,
                                          currentIndex: Math.min(
                                            prev.questions.length - 1,
                                            prev.currentIndex + 1
                                          ),
                                        }
                                      : prev
                                  )
                                }
                                className="min-h-[42px] px-4 rounded-xl text-xs font-semibold bg-teal-700 hover:bg-teal-800 text-white disabled:opacity-40"
                              >
                                Next →
                              </button>
                            </div>
                          </div>
                        </>
                      )}
                    </div>

                    {/* Desktop Question Palette Side Panel */}
                    <aside className="hidden md:block md:col-span-4 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-4 space-y-4 shadow-sm sticky top-20">
                      <div className="flex items-center justify-between">
                        <h3 className="text-sm font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
                          <span>Question Palette</span>
                          <InfoTip
                            title="Question Palette"
                            align="right"
                            text="Jump to any question directly. Green = answered, Purple = marked for second-pass review (still scored if an option is selected), Gray = unseen."
                          />
                        </h3>
                        <span className="text-xs text-stone-500">
                          {answeredCount}/{session.questions.length}
                        </span>
                      </div>

                      <div className="grid grid-cols-5 gap-2 max-h-80 overflow-y-auto p-1">
                        {session.questions.map((item, idx) => {
                          const st = session.answers[item.ref];
                          const isCurrent = idx === session.currentIndex;
                          const isMarked = Boolean(st?.marked);
                          const isAnswered = st?.selected !== null && st?.selected !== undefined;
                          let cls =
                            'bg-stone-100 text-stone-700 dark:bg-stone-800 dark:text-stone-300 hover:bg-stone-200 dark:hover:bg-stone-700';
                          if (isMarked) {
                            cls = 'bg-purple-600 text-white hover:bg-purple-700';
                          } else if (isAnswered) {
                            cls = 'bg-emerald-600 text-white hover:bg-emerald-700';
                          }
                          return (
                            <button
                              key={item.ref}
                              type="button"
                              onClick={() =>
                                setSession((prev) =>
                                  prev ? { ...prev, currentIndex: idx } : prev
                                )
                              }
                              className={`relative h-10 rounded-lg text-xs font-bold transition-all ${cls} ${
                                isCurrent
                                  ? 'ring-2 ring-offset-2 ring-teal-600 dark:ring-offset-stone-900'
                                  : ''
                              }`}
                            >
                              {idx + 1}
                              {isMarked && isAnswered && (
                                <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-emerald-300" />
                              )}
                            </button>
                          );
                        })}
                      </div>

                      <div className="grid grid-cols-3 gap-2 pt-2 border-t border-stone-100 dark:border-stone-800 text-[11px] text-stone-500 dark:text-stone-400">
                        <div className="flex items-center gap-1.5">
                          <span className="w-3 h-3 rounded bg-emerald-600" />
                          <span>Answered</span>
                        </div>
                        <div className="flex items-center gap-1.5">
                          <span className="w-3 h-3 rounded bg-purple-600" />
                          <span>Marked</span>
                        </div>
                        <div className="flex items-center gap-1.5">
                          <span className="w-3 h-3 rounded bg-stone-200 dark:bg-stone-700" />
                          <span>Unseen</span>
                        </div>
                      </div>
                    </aside>
                  </div>

                  {/* Submit Confirmation Modal */}
                  <Modal
                    open={submitModalOpen}
                    onClose={() => !submittingMock && setSubmitModalOpen(false)}
                    title="Submit Mock Test?"
                  >
                    <div className="space-y-4">
                      <div className="grid grid-cols-3 gap-2 text-center">
                        <div className="rounded-xl bg-emerald-50 dark:bg-emerald-950/40 p-3">
                          <div className="text-xl font-bold text-emerald-700 dark:text-emerald-300">
                            {answeredCount}
                          </div>
                          <div className="text-xs text-stone-600 dark:text-stone-400">Answered</div>
                        </div>
                        <div className="rounded-xl bg-purple-50 dark:bg-purple-950/40 p-3">
                          <div className="text-xl font-bold text-purple-700 dark:text-purple-300">
                            {markedCount}
                          </div>
                          <div className="text-xs text-stone-600 dark:text-stone-400">Marked</div>
                        </div>
                        <div className="rounded-xl bg-stone-100 dark:bg-stone-800 p-3">
                          <div className="text-xl font-bold text-stone-700 dark:text-stone-200">
                            {session.questions.length - answeredCount}
                          </div>
                          <div className="text-xs text-stone-600 dark:text-stone-400">Skipped</div>
                        </div>
                      </div>
                      <p className="text-xs text-stone-500 dark:text-stone-400">
                        Negative marking of −{session.negative_marking} applies to wrong answers.
                        Skipped questions score 0.
                      </p>
                      <div className="flex justify-end gap-2">
                        <button
                          type="button"
                          onClick={() => setSubmitModalOpen(false)}
                          className="min-h-[42px] px-4 rounded-xl text-sm font-medium border border-stone-200 dark:border-stone-700"
                        >
                          Keep Reviewing
                        </button>
                        <button
                          type="button"
                          disabled={submittingMock}
                          onClick={() => {
                            void handleSubmitMock(session);
                          }}
                          className="min-h-[42px] px-4 rounded-xl text-sm font-semibold bg-teal-700 hover:bg-teal-800 text-white"
                        >
                          {submittingMock ? 'Scoring…' : 'Confirm Submit'}
                        </button>
                      </div>
                    </div>
                  </Modal>

                  {/* Abandon Confirmation Modal */}
                  <Modal
                    open={abandonModalOpen}
                    onClose={() => setAbandonModalOpen(false)}
                    title="Exit Active Mock?"
                  >
                    <div className="space-y-4">
                      <p className="text-sm text-stone-600 dark:text-stone-300">
                        Exiting will discard your current mock attempt without saving a score.
                      </p>
                      <div className="flex justify-end gap-2">
                        <button
                          type="button"
                          onClick={() => setAbandonModalOpen(false)}
                          className="min-h-[42px] px-4 rounded-xl text-sm font-medium border border-stone-200 dark:border-stone-700"
                        >
                          Cancel
                        </button>
                        <button
                          type="button"
                          onClick={() => {
                            setAbandonModalOpen(false);
                            setSession(null);
                            setActiveMock(null);
                          }}
                          className="min-h-[42px] px-4 rounded-xl text-sm font-semibold bg-rose-600 hover:bg-rose-700 text-white"
                        >
                          Discard Mock
                        </button>
                      </div>
                    </div>
                  </Modal>
                </div>
              );
            })()
          ) : (
            /* MOCK SETUP CARD */
            <div className="max-w-2xl mx-auto rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 sm:p-6 space-y-5 shadow-sm">
              <div>
                <h2 className="text-lg font-bold text-stone-900 dark:text-stone-50 inline-flex items-center gap-1.5">
                  <span>Configure Timed Mock</span>
                  <InfoTip
                    title="Mock Test Modes"
                    align="left"
                    text="PYQ Paper enforces official timing (90m for Paper I/II, 120m for Paper III); Topic Drill mixes PYQs and MCQ flashcards for a chosen topic; CA Drill quizzes Current Affairs MCQs at 54s/Q."
                  />
                </h2>
                <p className="text-xs sm:text-sm text-stone-500 dark:text-stone-400 mt-0.5">
                  Answers persist locally during the test so an accidental refresh won&apos;t lose
                  progress.
                </p>
              </div>

              {/* Mode Cards */}
              <div className="grid grid-cols-3 gap-2.5">
                {(
                  [
                    { id: 'pyq_paper', title: 'PYQ Paper', desc: 'Past paper simulation' },
                    { id: 'topic_drill', title: 'Topic Drill', desc: 'PYQs + MCQ cards' },
                    { id: 'ca_drill', title: 'CA Drill', desc: 'Current affairs MCQs' },
                  ] as const
                ).map((m) => (
                  <button
                    key={m.id}
                    type="button"
                    onClick={() => setMockMode(m.id)}
                    className={`min-h-[64px] p-3 rounded-xl border text-left transition-all ${
                      mockMode === m.id
                        ? 'bg-teal-50 dark:bg-teal-950/50 border-teal-600 text-teal-950 dark:text-teal-50 ring-1 ring-teal-600'
                        : 'bg-cream-50 dark:bg-stone-800/60 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200'
                    }`}
                  >
                    <div className="text-xs sm:text-sm font-bold">{m.title}</div>
                    <div className="text-[11px] text-stone-500 dark:text-stone-400 mt-0.5">
                      {m.desc}
                    </div>
                  </button>
                ))}
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                {mockMode !== 'ca_drill' && (
                  <label className="block space-y-1.5">
                    <span className="text-xs font-semibold uppercase tracking-wide text-stone-600 dark:text-stone-400">
                      Paper
                    </span>
                    <select
                      value={mockPaper}
                      onChange={(e) => setMockPaper(e.target.value)}
                      className="w-full min-h-[44px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                    >
                      <option value="">Any Paper</option>
                      {paperOptions.map((p) => (
                        <option key={p.code} value={p.code}>
                          {p.label}
                        </option>
                      ))}
                    </select>
                  </label>
                )}

                {mockMode === 'pyq_paper' && (
                  <label className="block space-y-1.5">
                    <span className="text-xs font-semibold uppercase tracking-wide text-stone-600 dark:text-stone-400">
                      Exam Year
                    </span>
                    <select
                      value={mockYear}
                      onChange={(e) => setMockYear(e.target.value)}
                      className="w-full min-h-[44px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                    >
                      <option value="">All Available Years</option>
                      {meta.years.map((y) => (
                        <option key={y} value={String(y)}>
                          {y}
                        </option>
                      ))}
                    </select>
                  </label>
                )}

                {mockMode === 'topic_drill' && (
                  <label className="block space-y-1.5">
                    <span className="text-xs font-semibold uppercase tracking-wide text-stone-600 dark:text-stone-400">
                      Topic (Optional)
                    </span>
                    <select
                      value={mockTopicId}
                      onChange={(e) => setMockTopicId(e.target.value)}
                      className="w-full min-h-[44px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                    >
                      <option value="">All Topics in Paper</option>
                      {flatTopics
                        .filter((t) => !mockPaper || t.paper_code === mockPaper)
                        .map((t) => (
                          <option key={t.id} value={t.id}>
                            {t.subject_title ? `${t.subject_title} — ` : ''}
                            {t.title}
                          </option>
                        ))}
                    </select>
                  </label>
                )}

                <label className="block space-y-1.5">
                  <span className="text-xs font-semibold uppercase tracking-wide text-stone-600 dark:text-stone-400 inline-flex items-center gap-1.5">
                    <span>Question Count</span>
                    <InfoTip
                      title="Mock Length & Timer"
                      align="right"
                      text="Full Paper loads the complete official paper count (100 Qs / 90m for P-I & P-II, 200 Qs / 120m for P-III). Shorter counts scale the timer proportionally per question."
                    />
                  </span>
                  <select
                    value={mockCount}
                    onChange={(e) => setMockCount(Number(e.target.value))}
                    className="w-full min-h-[44px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                  >
                    <option value={10}>10 Questions (Quick Drill)</option>
                    <option value={20}>
                      {mockMode === 'pyq_paper' ? 'Full Paper (Default)' : '20 Questions'}
                    </option>
                    <option value={50}>50 Questions</option>
                    <option value={100}>100 Questions</option>
                    <option value={200}>200 Questions (Language Paper)</option>
                  </select>
                </label>
              </div>

              <button
                type="button"
                disabled={startingMock}
                onClick={() => {
                  void handleStartMock();
                }}
                className="w-full min-h-[48px] rounded-xl font-semibold text-base bg-teal-700 hover:bg-teal-800 text-white shadow-sm transition-colors disabled:opacity-50"
              >
                {startingMock ? 'Building Mock…' : 'Start Timed Mock'}
              </button>
            </div>
          )}
        </div>
      )}

      {/* ===================================================================== */}
      {/* HISTORY TAB                                                           */}
      {/* ===================================================================== */}
      {activeTab === 'history' && (
        <div>
          {historyError && (
            <div className="mb-4 rounded-xl p-4 bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-800 text-sm text-rose-800 dark:text-rose-200">
              {historyError}
            </div>
          )}

          {mockResult ? (
            renderResultView(mockResult, '← Back to History', () => setMockResult(null))
          ) : historyLoading ? (
            <div className="space-y-3 animate-pulse">
              {[1, 2, 3].map((i) => (
                <div
                  key={i}
                  className="h-20 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800"
                />
              ))}
            </div>
          ) : historyList.length === 0 ? (
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-8 text-center space-y-3">
              <p className="text-sm text-stone-500 dark:text-stone-400">
                No mock attempts recorded yet. Take a timed mock to see sectional qualifying and
                topic accuracy breakdowns!
              </p>
              <button
                type="button"
                onClick={() => switchTab('mock')}
                className="min-h-[42px] px-4 rounded-xl text-sm font-semibold bg-teal-700 text-white"
              >
                Start First Mock
              </button>
            </div>
          ) : (
            <div className="space-y-2.5">
              {historyList.map((m) => (
                <button
                  key={m.id}
                  type="button"
                  disabled={loadingDetailId === m.id}
                  onClick={() => {
                    void openHistoryAttempt(m.id);
                  }}
                  className="w-full text-left rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 hover:border-teal-500 p-4 flex flex-wrap items-center justify-between gap-3 transition-colors shadow-sm"
                >
                  <div className="space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-sm font-bold text-stone-900 dark:text-stone-100">
                        {m.mode.replace('_', ' ').toUpperCase()}
                      </span>
                      {m.paper_code && (
                        <span className="text-xs px-2 py-0.5 rounded bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300 font-medium">
                          {formatPaperCode(m.paper_code)}
                        </span>
                      )}
                      {m.year && (
                        <span className="text-xs px-2 py-0.5 rounded bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300 font-medium">
                          {m.year}
                        </span>
                      )}
                    </div>
                    <div className="text-xs text-stone-500 dark:text-stone-400">
                      {formatDateTimeShort(m.created_at)} · {formatDurationSec(m.duration_sec)} ·{' '}
                      {m.correct}R / {m.wrong}W / {m.skipped}S
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    <div className="text-right">
                      <div className="text-lg font-bold text-teal-700 dark:text-teal-400 font-mono">
                        {m.net_score.toFixed(2)} / {m.max_marks}
                      </div>
                      <div className="text-xs text-stone-500">{m.percentage.toFixed(1)}%</div>
                    </div>
                    <span className="text-xs font-semibold text-stone-400">
                      {loadingDetailId === m.id ? '…' : '→'}
                    </span>
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
