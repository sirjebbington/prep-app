import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { api } from '../api/client';
import type {
  AdminCardPatchIn,
  AdminInventoryOut,
  CardOut,
  CardStatus,
  CardType,
  ExamSummaryOut,
  PyqImportResultOut,
  SourceProfileIn,
  SourceProfileOut,
  SourceType,
  SyllabusTreeNodeOut,
} from '../api/types';
import { InfoTip } from '../components/InfoTip';
import { Modal } from '../components/Modal';
import { useActiveExam } from '../context/ExamContext';
import { flattenSyllabusTopics, formatPaperCode } from '../lib/format';

type AdminTab = 'inbox' | 'exams' | 'pyq_import' | 'sources' | 'inventory';

export function AdminPage() {
  const { refreshExam } = useActiveExam();

  const [tab, setTab] = useState<AdminTab>('inbox');
  const [syllabus, setSyllabus] = useState<SyllabusTreeNodeOut[]>([]);
  const [notice, setNotice] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const flatTopics = useMemo(() => flattenSyllabusTopics(syllabus), [syllabus]);

  const loadSyllabus = useCallback(async () => {
    try {
      const tree = await api<SyllabusTreeNodeOut[]>('/syllabus');
      setSyllabus(tree);
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    void loadSyllabus();
  }, [loadSyllabus]);

  // =========================================================================
  // 1. INBOX STATE
  // =========================================================================
  const [inboxStatus, setInboxStatus] = useState<CardStatus>('pending_review');
  const [inboxCards, setInboxCards] = useState<CardOut[]>([]);
  const [inboxLoading, setInboxLoading] = useState(false);
  const [selectedIds, setSelectedIds] = useState<Set<string>>(() => new Set());
  const [bulkWorking, setBulkWorking] = useState(false);

  // Edit Card Modal state
  const [editingCard, setEditingCard] = useState<CardOut | null>(null);
  const [editTopicId, setEditTopicId] = useState('');
  const [editType, setEditType] = useState<CardType>('basic');
  const [editFront, setEditFront] = useState('');
  const [editBack, setEditBack] = useState('');
  const [editOptions, setEditOptions] = useState<[string, string, string, string]>(['', '', '', '']);
  const [editCorrectIdx, setEditCorrectIdx] = useState(0);
  const [editExplanation, setEditExplanation] = useState('');
  const [editMnemonic, setEditMnemonic] = useState('');
  const [editIsCa, setEditIsCa] = useState(false);
  const [editEventMonth, setEditEventMonth] = useState('');
  const [editSourceUrl, setEditSourceUrl] = useState('');
  const [editTags, setEditTags] = useState('');
  const [editStatus, setEditStatus] = useState<CardStatus>('published');
  const [savingCard, setSavingCard] = useState(false);

  const loadInbox = useCallback(async () => {
    setInboxLoading(true);
    setError(null);
    try {
      const rows = await api<CardOut[]>(`/admin/inbox?status=${encodeURIComponent(inboxStatus)}`);
      setInboxCards(rows);
      setSelectedIds(new Set());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load inbox');
    } finally {
      setInboxLoading(false);
    }
  }, [inboxStatus]);

  useEffect(() => {
    if (tab === 'inbox') {
      void loadInbox();
    }
  }, [tab, loadInbox]);

  const toggleSelectAll = () => {
    if (selectedIds.size === inboxCards.length) {
      setSelectedIds(new Set());
    } else {
      setSelectedIds(new Set(inboxCards.map((c) => c.id)));
    }
  };

  const toggleSelectOne = (id: string) => {
    setSelectedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  const handleBulkAction = async (action: 'approve' | 'reject' | 'archive') => {
    if (selectedIds.size === 0 || bulkWorking) return;
    setBulkWorking(true);
    setError(null);
    setNotice(null);
    try {
      const res = await api<{ updated: number }>('/admin/cards/bulk', {
        method: 'POST',
        body: { ids: Array.from(selectedIds), action },
      });
      setNotice(`Updated ${res.updated} card(s) (${action}).`);
      await loadInbox();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Bulk action failed');
    } finally {
      setBulkWorking(false);
    }
  };

  const openEditModal = (card: CardOut) => {
    setEditingCard(card);
    setEditTopicId(card.topic_id);
    setEditType(
      card.card_type === 'cloze' || card.card_type === 'mcq' ? card.card_type : 'basic'
    );
    setEditFront(card.front);
    setEditBack(card.back);
    const opts = card.options ?? [];
    setEditOptions([opts[0] ?? '', opts[1] ?? '', opts[2] ?? '', opts[3] ?? '']);
    setEditCorrectIdx(card.correct_option_index ?? 0);
    setEditExplanation(card.explanation ?? '');
    setEditMnemonic(card.mnemonic_note ?? '');
    setEditIsCa(card.is_current_affairs);
    setEditEventMonth(card.event_month ?? '');
    setEditSourceUrl(card.source_url ?? '');
    setEditTags((card.tags ?? []).join(', '));
    setEditStatus(
      card.status === 'pending_review' || card.status === 'archived'
        ? card.status
        : 'published'
    );
  };

  const handleSaveCardEdit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingCard) return;
    setSavingCard(true);
    setError(null);
    try {
      const payload: AdminCardPatchIn = {
        topic_id: editTopicId,
        card_type: editType,
        front: editFront,
        back: editBack,
        explanation: editExplanation,
        mnemonic_note: editMnemonic,
        is_current_affairs: editIsCa,
        event_month: editEventMonth,
        source_url: editSourceUrl,
        tags: editTags
          .split(',')
          .map((t) => t.trim())
          .filter(Boolean),
        status: editStatus,
      };
      if (editType === 'mcq') {
        payload.options = [...editOptions];
        payload.correct_option_index = editCorrectIdx;
      }

      await api<CardOut>(`/admin/cards/${editingCard.id}`, {
        method: 'PATCH',
        body: payload,
      });
      setEditingCard(null);
      setNotice('Card updated successfully.');
      await loadInbox();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update card');
    } finally {
      setSavingCard(false);
    }
  };

  // =========================================================================
  // 2. EXAMS STATE
  // =========================================================================
  const [exams, setExams] = useState<ExamSummaryOut[]>([]);
  const [examsLoading, setExamsLoading] = useState(false);
  const [activatingId, setActivatingId] = useState<string | null>(null);
  const [seedJsonText, setSeedJsonText] = useState('');
  const [importingSeed, setImportingSeed] = useState(false);
  const [seedResult, setSeedResult] = useState<Record<string, number> | null>(null);

  const loadExams = useCallback(async () => {
    setExamsLoading(true);
    setError(null);
    try {
      const rows = await api<ExamSummaryOut[]>('/exams');
      setExams(rows);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load exams');
    } finally {
      setExamsLoading(false);
    }
  }, []);

  useEffect(() => {
    if (tab === 'exams') {
      void loadExams();
    }
  }, [tab, loadExams]);

  const handleActivateExam = async (examId: string) => {
    setActivatingId(examId);
    setError(null);
    setNotice(null);
    try {
      const activated = await api<ExamSummaryOut>(
        `/admin/exams/${encodeURIComponent(examId)}/activate`,
        { method: 'POST' }
      );
      setNotice(`Activated exam: ${activated.name}`);
      await Promise.all([loadExams(), refreshExam(), loadSyllabus()]);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to activate exam');
    } finally {
      setActivatingId(null);
    }
  };

  const handleSeedFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const text = await file.text();
    setSeedJsonText(text);
  };

  const handleImportExamSeed = async () => {
    if (!seedJsonText.trim() || importingSeed) return;
    setImportingSeed(true);
    setError(null);
    setNotice(null);
    setSeedResult(null);
    try {
      const parsed: unknown = JSON.parse(seedJsonText);
      const res = await api<Record<string, number>>('/admin/exams/import', {
        method: 'POST',
        body: parsed,
      });
      setSeedResult(res);
      setNotice('Exam seed imported cleanly.');
      await Promise.all([loadExams(), refreshExam(), loadSyllabus()]);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Invalid JSON or import failed');
    } finally {
      setImportingSeed(false);
    }
  };

  // =========================================================================
  // 3. PYQ IMPORT STATE
  // =========================================================================
  const [pyqFormat, setPyqFormat] = useState<'json' | 'csv'>('json');
  const [pyqContent, setPyqContent] = useState('');
  const [pyqImporting, setPyqImporting] = useState(false);
  const [pyqImportResult, setPyqImportResult] = useState<PyqImportResultOut | null>(null);

  const handlePyqFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (file.name.toLowerCase().endsWith('.csv')) setPyqFormat('csv');
    else if (file.name.toLowerCase().endsWith('.json')) setPyqFormat('json');
    const text = await file.text();
    setPyqContent(text);
  };

  const handleRunPyqImport = async (dryRun: boolean) => {
    if (!pyqContent.trim() || pyqImporting) return;
    setPyqImporting(true);
    setError(null);
    setNotice(null);
    try {
      const res = await api<PyqImportResultOut>('/admin/pyqs/import', {
        method: 'POST',
        body: {
          format: pyqFormat,
          content: pyqContent,
          dry_run: dryRun,
        },
      });
      setPyqImportResult(res);
      if (!dryRun) {
        setNotice(`Imported ${res.inserted} PYQ(s) (${res.duplicates} duplicates skipped).`);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'PYQ import failed');
    } finally {
      setPyqImporting(false);
    }
  };

  // =========================================================================
  // 4. SOURCES STATE
  // =========================================================================
  const [sources, setSources] = useState<SourceProfileOut[]>([]);
  const [sourcesLoading, setSourcesLoading] = useState(false);
  const [togglingSourceId, setTogglingSourceId] = useState<number | null>(null);

  const [newSrcName, setNewSrcName] = useState('');
  const [newSrcType, setNewSrcType] = useState<SourceType>('rss');
  const [newSrcUrl, setNewSrcUrl] = useState('');
  const [newSrcTopic, setNewSrcTopic] = useState('');
  const [newSrcIsCa, setNewSrcIsCa] = useState(true);
  const [addingSource, setAddingSource] = useState(false);

  const loadSources = useCallback(async () => {
    setSourcesLoading(true);
    setError(null);
    try {
      const rows = await api<SourceProfileOut[]>('/admin/sources');
      setSources(rows);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load sources');
    } finally {
      setSourcesLoading(false);
    }
  }, []);

  useEffect(() => {
    if (tab === 'sources') {
      void loadSources();
    }
  }, [tab, loadSources]);

  const handleToggleSource = async (src: SourceProfileOut) => {
    setTogglingSourceId(src.id);
    setError(null);
    try {
      const updated = await api<SourceProfileOut>(`/admin/sources/${src.id}`, {
        method: 'PATCH',
        body: { enabled: !src.enabled },
      });
      setSources((prev) => prev.map((s) => (s.id === updated.id ? updated : s)));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to toggle source');
    } finally {
      setTogglingSourceId(null);
    }
  };

  const handleCreateSource = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSrcName.trim() || !newSrcUrl.trim() || addingSource) return;
    setAddingSource(true);
    setError(null);
    setNotice(null);
    try {
      const payload: SourceProfileIn = {
        name: newSrcName.trim(),
        source_type: newSrcType,
        url_or_query: newSrcUrl.trim(),
        default_topic_id: newSrcTopic || null,
        is_current_affairs: newSrcIsCa,
        enabled: true,
      };
      const created = await api<SourceProfileOut>('/admin/sources', {
        method: 'POST',
        body: payload,
      });
      setSources((prev) => [...prev, created]);
      setNewSrcName('');
      setNewSrcUrl('');
      setNewSrcTopic('');
      setNotice(`Added source "${created.name}".`);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add source');
    } finally {
      setAddingSource(false);
    }
  };

  // =========================================================================
  // 5. INVENTORY STATE
  // =========================================================================
  const [inventory, setInventory] = useState<AdminInventoryOut | null>(null);
  const [inventoryLoading, setInventoryLoading] = useState(false);

  const loadInventory = useCallback(async () => {
    setInventoryLoading(true);
    setError(null);
    try {
      const data = await api<AdminInventoryOut>('/admin/inventory');
      setInventory(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load inventory');
    } finally {
      setInventoryLoading(false);
    }
  }, []);

  useEffect(() => {
    if (tab === 'inventory') {
      void loadInventory();
    }
  }, [tab, loadInventory]);

  return (
    <div className="space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-stone-900 dark:text-stone-50">
            Admin Console
          </h1>
          <p className="text-xs sm:text-sm text-stone-500 dark:text-stone-400">
            Moderate ingested cards, manage exams, import PYQs, and configure content sources.
          </p>
        </div>
      </div>

      {/* 5 Tabs */}
      <div className="flex items-center gap-2 flex-wrap pb-1">
        <div className="flex items-center gap-1.5 overflow-x-auto">
          {(
            [
              { id: 'inbox', label: 'Inbox' },
              { id: 'exams', label: 'Exams' },
              { id: 'pyq_import', label: 'PYQ Import' },
              { id: 'sources', label: 'Sources' },
              { id: 'inventory', label: 'Inventory' },
            ] as const
          ).map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => {
                setTab(t.id);
                setError(null);
                setNotice(null);
              }}
              className={`min-h-[40px] px-4 rounded-xl text-xs sm:text-sm font-semibold whitespace-nowrap border transition-colors ${
                tab === t.id
                  ? 'bg-teal-700 text-white border-teal-700 shadow-sm'
                  : 'bg-white dark:bg-stone-900 border-stone-200 dark:border-stone-800 text-stone-600 dark:text-stone-300 hover:border-teal-500'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
        <InfoTip
          title="Admin Console Tabs"
          align="right"
          text="Inbox: approve/edit/reject cards staged by scripts/ingest.py. Exams: switch active exam or import a new JSON seed. PYQ Import: upload CSV/JSON PYQs with dry-run preview. Sources: toggle/add RSS & news queries. Inventory: live DB counts."
        />
      </div>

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

      {/* ===================================================================== */}
      {/* TAB 1: INBOX                                                          */}
      {/* ===================================================================== */}
      {tab === 'inbox' && (
        <div className="space-y-4">
          <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-4 flex flex-wrap items-center justify-between gap-3 shadow-sm">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-xs font-semibold text-stone-500 uppercase inline-flex items-center gap-1">
                <span>Status:</span>
                <InfoTip
                  title="Card Moderation Status"
                  align="left"
                  text="pending_review = newly staged by batch ingestion CLI awaiting approval; published = live in learner decks; archived = rejected or hidden."
                />
              </span>
              {(['pending_review', 'published', 'archived'] as const).map((st) => (
                <button
                  key={st}
                  type="button"
                  onClick={() => setInboxStatus(st)}
                  className={`min-h-[36px] px-3 rounded-lg text-xs font-semibold border transition-colors ${
                    inboxStatus === st
                      ? 'bg-teal-700 text-white border-teal-700'
                      : 'bg-cream-50 dark:bg-stone-800 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-300'
                  }`}
                >
                  {st.replace('_', ' ')}
                </button>
              ))}
            </div>

            <div className="flex items-center gap-2 flex-wrap">
              <label className="inline-flex items-center gap-2 text-xs font-semibold text-stone-600 dark:text-stone-300 mr-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={inboxCards.length > 0 && selectedIds.size === inboxCards.length}
                  onChange={toggleSelectAll}
                  className="w-4 h-4 accent-teal-700"
                />
                <span>Select all ({selectedIds.size})</span>
              </label>

              <button
                type="button"
                disabled={selectedIds.size === 0 || bulkWorking}
                onClick={() => {
                  void handleBulkAction('approve');
                }}
                className="min-h-[38px] px-3.5 rounded-xl text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 text-white disabled:opacity-40"
              >
                Approve
              </button>
              <button
                type="button"
                disabled={selectedIds.size === 0 || bulkWorking}
                onClick={() => {
                  void handleBulkAction('reject');
                }}
                className="min-h-[38px] px-3.5 rounded-xl text-xs font-semibold bg-rose-600 hover:bg-rose-700 text-white disabled:opacity-40"
              >
                Reject / Archive
              </button>
            </div>
          </div>

          {inboxLoading ? (
            <div className="h-48 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 animate-pulse" />
          ) : inboxCards.length === 0 ? (
            <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-8 text-center text-sm text-stone-500 dark:text-stone-400">
              No cards with status &ldquo;{inboxStatus.replace('_', ' ')}&rdquo;.
            </div>
          ) : (
            <div className="space-y-2.5">
              {inboxCards.map((card) => {
                const checked = selectedIds.has(card.id);
                return (
                  <div
                    key={card.id}
                    className={`rounded-2xl bg-white dark:bg-stone-900 border p-4 flex items-start gap-3 shadow-sm ${
                      checked
                        ? 'border-teal-500 ring-1 ring-teal-500'
                        : 'border-stone-200/90 dark:border-stone-800'
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => toggleSelectOne(card.id)}
                      className="mt-1 w-4 h-4 accent-teal-700 shrink-0"
                    />
                    <div className="flex-1 min-w-0 space-y-1.5">
                      <div className="flex flex-wrap items-center gap-1.5 text-[11px]">
                        <span className="px-2 py-0.5 rounded bg-stone-100 dark:bg-stone-800 font-semibold uppercase">
                          {card.card_type}
                        </span>
                        {card.paper_code && (
                          <span className="px-2 py-0.5 rounded bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300 font-medium">
                            {formatPaperCode(card.paper_code)}
                          </span>
                        )}
                        <span className="text-stone-500 dark:text-stone-400">
                          {card.topic_title || card.topic_id}
                        </span>
                        {card.is_current_affairs && (
                          <span className="px-2 py-0.5 rounded bg-amber-100 dark:bg-amber-950 text-amber-800 dark:text-amber-300 font-medium">
                            CA {card.event_month ?? ''}
                          </span>
                        )}
                      </div>
                      <p className="text-sm font-semibold text-stone-900 dark:text-stone-100">
                        {card.front}
                      </p>
                      <p className="text-xs text-stone-600 dark:text-stone-300 line-clamp-2">
                        <strong>Back:</strong> {card.back}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => openEditModal(card)}
                      className="shrink-0 min-h-[38px] px-3 rounded-xl text-xs font-semibold border border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200 hover:bg-stone-100 dark:hover:bg-stone-800"
                    >
                      Edit
                    </button>
                  </div>
                );
              })}
            </div>
          )}

          {/* Inline Edit Card Modal */}
          <Modal
            open={editingCard !== null}
            onClose={() => !savingCard && setEditingCard(null)}
            title="Edit Flashcard"
            maxWidthClass="max-w-2xl"
          >
            <form
              onSubmit={(e) => {
                void handleSaveCardEdit(e);
              }}
              className="space-y-4"
            >
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                    Type
                  </span>
                  <select
                    value={editType}
                    onChange={(e) => setEditType(e.target.value as CardType)}
                    className="w-full h-10 px-2.5 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs"
                  >
                    <option value="basic">basic</option>
                    <option value="cloze">cloze</option>
                    <option value="mcq">mcq</option>
                  </select>
                </label>

                <label className="block space-y-1">
                  <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                    Status
                  </span>
                  <select
                    value={editStatus}
                    onChange={(e) => setEditStatus(e.target.value as CardStatus)}
                    className="w-full h-10 px-2.5 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs"
                  >
                    <option value="pending_review">pending_review</option>
                    <option value="published">published</option>
                    <option value="archived">archived</option>
                  </select>
                </label>

                <label className="block space-y-1">
                  <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                    Topic
                  </span>
                  <select
                    value={editTopicId}
                    onChange={(e) => setEditTopicId(e.target.value)}
                    className="w-full h-10 px-2.5 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs"
                  >
                    {editTopicId && !flatTopics.some((t) => t.id === editTopicId) && (
                      <option value={editTopicId}>{editTopicId}</option>
                    )}
                    {flatTopics.map((t) => (
                      <option key={t.id} value={t.id}>
                        {t.title}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <label className="block space-y-1">
                <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                  Front
                </span>
                <textarea
                  rows={3}
                  required
                  value={editFront}
                  onChange={(e) => setEditFront(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm"
                />
              </label>

              <label className="block space-y-1">
                <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                  Back
                </span>
                <textarea
                  rows={2}
                  required
                  value={editBack}
                  onChange={(e) => setEditBack(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm"
                />
              </label>

              {editType === 'mcq' && (
                <div className="space-y-2 rounded-xl bg-cream-50 dark:bg-stone-800/60 p-3 border border-stone-200 dark:border-stone-700">
                  <div className="text-xs font-semibold text-stone-600 dark:text-stone-300">
                    MCQ Options (select correct answer)
                  </div>
                  {editOptions.map((opt, idx) => (
                    <div key={idx} className="flex items-center gap-2">
                      <input
                        type="radio"
                        name="correct-option"
                        checked={editCorrectIdx === idx}
                        onChange={() => setEditCorrectIdx(idx)}
                        className="accent-teal-700"
                      />
                      <input
                        type="text"
                        value={opt}
                        placeholder={`Option ${idx + 1}`}
                        onChange={(e) => {
                          const next: [string, string, string, string] = [...editOptions];
                          next[idx] = e.target.value;
                          setEditOptions(next);
                        }}
                        className="flex-1 h-9 px-2.5 rounded-lg border border-stone-200 dark:border-stone-700 bg-white dark:bg-stone-900 text-xs"
                      />
                    </div>
                  ))}
                </div>
              )}

              <label className="block space-y-1">
                <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                  Explanation
                </span>
                <textarea
                  rows={2}
                  value={editExplanation}
                  onChange={(e) => setEditExplanation(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm"
                />
              </label>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <label className="block space-y-1">
                  <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                    Mnemonic Note
                  </span>
                  <input
                    type="text"
                    value={editMnemonic}
                    onChange={(e) => setEditMnemonic(e.target.value)}
                    className="w-full h-10 px-2.5 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs"
                  />
                </label>

                <label className="block space-y-1">
                  <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                    Tags (comma separated)
                  </span>
                  <input
                    type="text"
                    value={editTags}
                    onChange={(e) => setEditTags(e.target.value)}
                    className="w-full h-10 px-2.5 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs"
                  />
                </label>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 items-end">
                <label className="flex items-center gap-2 h-10 text-xs font-semibold cursor-pointer">
                  <input
                    type="checkbox"
                    checked={editIsCa}
                    onChange={(e) => setEditIsCa(e.target.checked)}
                    className="w-4 h-4 accent-teal-700"
                  />
                  <span>Current Affairs</span>
                </label>
                <label className="block space-y-1">
                  <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                    Event Month (YYYY-MM)
                  </span>
                  <input
                    type="text"
                    placeholder="2025-11"
                    value={editEventMonth}
                    onChange={(e) => setEditEventMonth(e.target.value)}
                    className="w-full h-10 px-2.5 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs"
                  />
                </label>
                <label className="block space-y-1">
                  <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                    Source URL
                  </span>
                  <input
                    type="url"
                    value={editSourceUrl}
                    onChange={(e) => setEditSourceUrl(e.target.value)}
                    className="w-full h-10 px-2.5 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-xs"
                  />
                </label>
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setEditingCard(null)}
                  className="min-h-[42px] px-4 rounded-xl text-sm font-medium border border-stone-200 dark:border-stone-700"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={savingCard}
                  className="min-h-[42px] px-5 rounded-xl text-sm font-semibold bg-teal-700 hover:bg-teal-800 text-white disabled:opacity-50"
                >
                  {savingCard ? 'Saving…' : 'Save Changes'}
                </button>
              </div>
            </form>
          </Modal>
        </div>
      )}

      {/* ===================================================================== */}
      {/* TAB 2: EXAMS                                                          */}
      {/* ===================================================================== */}
      {tab === 'exams' && (
        <div className="space-y-5">
          <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 space-y-3 shadow-sm">
            <h2 className="text-base font-bold text-stone-900 dark:text-stone-100">
              Configured Exams
            </h2>
            {examsLoading ? (
              <div className="h-24 rounded-xl bg-stone-100 dark:bg-stone-800 animate-pulse" />
            ) : (
              <div className="space-y-2.5">
                {exams.map((ex) => (
                  <div
                    key={ex.id}
                    className="rounded-xl border border-stone-200 dark:border-stone-800 p-4 flex flex-wrap items-center justify-between gap-3 bg-cream-50/50 dark:bg-stone-800/40"
                  >
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-bold text-sm text-stone-900 dark:text-stone-100">
                          {ex.name}
                        </span>
                        <span className="text-xs font-mono px-2 py-0.5 rounded bg-stone-200/70 dark:bg-stone-700">
                          {ex.code}
                        </span>
                        {ex.is_active && (
                          <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                            Active
                          </span>
                        )}
                      </div>
                      <div className="text-xs text-stone-500 dark:text-stone-400 mt-0.5">
                        ID: {ex.id} · Written: {ex.total_written_marks} marks · Negative: −
                        {ex.negative_marking}
                      </div>
                    </div>

                    <button
                      type="button"
                      disabled={ex.is_active || activatingId === ex.id}
                      onClick={() => {
                        void handleActivateExam(ex.id);
                      }}
                      className="min-h-[40px] px-4 rounded-xl text-xs font-semibold bg-teal-700 hover:bg-teal-800 text-white disabled:opacity-40"
                    >
                      {ex.is_active
                        ? 'Currently Active'
                        : activatingId === ex.id
                          ? 'Activating…'
                          : 'Activate'}
                    </button>
                  </div>
                ))}
              </div>
            )}
          </section>

          <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 space-y-4 shadow-sm">
            <div>
              <h2 className="text-base font-bold text-stone-900 dark:text-stone-100">
                Import Exam Seed JSON
              </h2>
              <p className="text-xs text-stone-500 dark:text-stone-400 mt-0.5">
                Upload or paste a complete exam seed JSON pack (exam, syllabus, cards, pyqs,
                source_profiles).
              </p>
            </div>

            <input
              type="file"
              accept=".json,application/json"
              onChange={(e) => {
                void handleSeedFileChange(e);
              }}
              className="block text-xs text-stone-600 dark:text-stone-300 file:mr-3 file:py-2 file:px-3.5 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-teal-50 file:text-teal-800 dark:file:bg-teal-950 dark:file:text-teal-200 hover:file:bg-teal-100"
            />

            <textarea
              rows={7}
              value={seedJsonText}
              onChange={(e) => setSeedJsonText(e.target.value)}
              placeholder='{"exam": {"id": "...", "name": "..."}, "syllabus": [...], "cards": [...]}'
              className="w-full p-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 font-mono text-xs"
            />

            <button
              type="button"
              disabled={!seedJsonText.trim() || importingSeed}
              onClick={() => {
                void handleImportExamSeed();
              }}
              className="min-h-[44px] px-5 rounded-xl text-sm font-semibold bg-teal-700 hover:bg-teal-800 text-white disabled:opacity-40"
            >
              {importingSeed ? 'Importing…' : 'Import Exam Seed'}
            </button>

            {seedResult && (
              <div className="rounded-xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800 p-4 text-xs text-emerald-900 dark:text-emerald-200">
                <div className="font-bold mb-1">Import Summary:</div>
                <div className="flex flex-wrap gap-3 font-mono">
                  {Object.entries(seedResult).map(([k, v]) => (
                    <span key={k}>
                      {k}: <strong>{v}</strong>
                    </span>
                  ))}
                </div>
              </div>
            )}
          </section>
        </div>
      )}

      {/* ===================================================================== */}
      {/* TAB 3: PYQ IMPORT                                                     */}
      {/* ===================================================================== */}
      {tab === 'pyq_import' && (
        <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 space-y-4 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-base font-bold text-stone-900 dark:text-stone-100">
                Import Previous Year Questions
              </h2>
              <p className="text-xs text-stone-500 dark:text-stone-400">
                Supports JSON list (or object with &ldquo;pyqs&rdquo;) and CSV with columns year,
                paper_code, subject, question_text, option_a..d, correct_option, explanation.
              </p>
            </div>

            <div className="inline-flex rounded-xl bg-stone-200/70 dark:bg-stone-800 p-1">
              {(['json', 'csv'] as const).map((fmt) => (
                <button
                  key={fmt}
                  type="button"
                  onClick={() => setPyqFormat(fmt)}
                  className={`min-h-[34px] px-3.5 rounded-lg text-xs font-bold uppercase ${
                    pyqFormat === fmt
                      ? 'bg-white dark:bg-stone-900 text-teal-800 dark:text-teal-300 shadow-sm'
                      : 'text-stone-600 dark:text-stone-400'
                  }`}
                >
                  {fmt}
                </button>
              ))}
            </div>
          </div>

          <input
            type="file"
            accept=".json,.csv,application/json,text/csv"
            onChange={(e) => {
              void handlePyqFileChange(e);
            }}
            className="block text-xs text-stone-600 dark:text-stone-300 file:mr-3 file:py-2 file:px-3.5 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-teal-50 file:text-teal-800 dark:file:bg-teal-950 dark:file:text-teal-200"
          />

          <textarea
            rows={8}
            value={pyqContent}
            onChange={(e) => setPyqContent(e.target.value)}
            placeholder={
              pyqFormat === 'json'
                ? '[{"year": 2022, "paper_code": "paper_1", "subject": "History", "question_text": "...", "options": ["A", "B", "C", "D"], "correct_option_index": 0, "explanation": "..."}]'
                : 'year,paper_code,subject,topic_id,question_text,option_a,option_b,option_c,option_d,correct_option,explanation'
            }
            className="w-full p-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 font-mono text-xs"
          />

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              disabled={!pyqContent.trim() || pyqImporting}
              onClick={() => {
                void handleRunPyqImport(true);
              }}
              className="min-h-[44px] px-4 rounded-xl text-sm font-semibold border border-teal-600 text-teal-800 dark:text-teal-300 hover:bg-teal-50 dark:hover:bg-teal-950/40 disabled:opacity-40"
            >
              {pyqImporting ? 'Checking…' : 'Dry Run Preview'}
            </button>
            <button
              type="button"
              disabled={!pyqContent.trim() || pyqImporting}
              onClick={() => {
                void handleRunPyqImport(false);
              }}
              className="min-h-[44px] px-5 rounded-xl text-sm font-semibold bg-teal-700 hover:bg-teal-800 text-white disabled:opacity-40"
            >
              {pyqImporting ? 'Importing…' : 'Import Now'}
            </button>
          </div>

          {pyqImportResult && (
            <div className="rounded-xl border border-stone-200 dark:border-stone-800 p-4 space-y-3 bg-cream-50/70 dark:bg-stone-800/40">
              <div className="text-xs font-bold uppercase tracking-wide text-stone-600 dark:text-stone-300">
                {pyqImportResult.dry_run ? 'Dry Run Result (No DB Changes)' : 'Import Completed'}
              </div>
              <div className="grid grid-cols-3 gap-3 text-center">
                <div className="rounded-xl bg-emerald-50 dark:bg-emerald-950/40 p-3">
                  <div className="text-xl font-bold text-emerald-700 dark:text-emerald-300">
                    {pyqImportResult.inserted}
                  </div>
                  <div className="text-xs text-stone-600 dark:text-stone-400">
                    {pyqImportResult.dry_run ? 'Would Insert' : 'Inserted'}
                  </div>
                </div>
                <div className="rounded-xl bg-amber-50 dark:bg-amber-950/40 p-3">
                  <div className="text-xl font-bold text-amber-700 dark:text-amber-300">
                    {pyqImportResult.duplicates}
                  </div>
                  <div className="text-xs text-stone-600 dark:text-stone-400">Duplicates</div>
                </div>
                <div className="rounded-xl bg-rose-50 dark:bg-rose-950/40 p-3">
                  <div className="text-xl font-bold text-rose-700 dark:text-rose-300">
                    {pyqImportResult.invalid}
                  </div>
                  <div className="text-xs text-stone-600 dark:text-stone-400">Invalid</div>
                </div>
              </div>

              {pyqImportResult.errors.length > 0 && (
                <div className="max-h-44 overflow-y-auto rounded-lg bg-white dark:bg-stone-900 border border-rose-200 dark:border-rose-900 p-3 space-y-1 text-xs">
                  {pyqImportResult.errors.map((errItem, idx) => (
                    <div key={idx} className="text-rose-700 dark:text-rose-300">
                      <strong>Row {errItem.index + 1}:</strong> {errItem.error}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </section>
      )}

      {/* ===================================================================== */}
      {/* TAB 4: SOURCES                                                        */}
      {/* ===================================================================== */}
      {tab === 'sources' && (
        <div className="space-y-5">
          <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 space-y-3 shadow-sm">
            <h2 className="text-base font-bold text-stone-900 dark:text-stone-100">
              Configured Source Profiles
            </h2>
            {sourcesLoading ? (
              <div className="h-32 rounded-xl bg-stone-100 dark:bg-stone-800 animate-pulse" />
            ) : sources.length === 0 ? (
              <p className="text-sm text-stone-500">No source profiles configured yet.</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm border-collapse">
                  <thead>
                    <tr className="border-b border-stone-200 dark:border-stone-800 text-xs uppercase text-stone-500">
                      <th className="text-left py-2 px-3">Name</th>
                      <th className="text-left py-2 px-3">Type</th>
                      <th className="text-left py-2 px-3">URL / Query</th>
                      <th className="text-center py-2 px-3">CA</th>
                      <th className="text-right py-2 px-3">Enabled</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sources.map((src) => (
                      <tr
                        key={src.id}
                        className="border-b border-stone-100 dark:border-stone-800/70"
                      >
                        <td className="py-2.5 px-3 font-semibold text-stone-900 dark:text-stone-100">
                          {src.name}
                        </td>
                        <td className="py-2.5 px-3 text-xs font-mono">{src.source_type}</td>
                        <td className="py-2.5 px-3 text-xs text-stone-500 dark:text-stone-400 max-w-[260px] truncate">
                          {src.url_or_query}
                        </td>
                        <td className="py-2.5 px-3 text-center text-xs">
                          {src.is_current_affairs ? 'Yes' : 'No'}
                        </td>
                        <td className="py-2.5 px-3 text-right">
                          <button
                            type="button"
                            disabled={togglingSourceId === src.id}
                            onClick={() => {
                              void handleToggleSource(src);
                            }}
                            className={`min-h-[34px] px-3 rounded-lg text-xs font-semibold transition-colors ${
                              src.enabled
                                ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
                                : 'bg-stone-200 text-stone-600 dark:bg-stone-800 dark:text-stone-400'
                            }`}
                          >
                            {src.enabled ? 'Enabled' : 'Disabled'}
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          <form
            onSubmit={(e) => {
              void handleCreateSource(e);
            }}
            className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 space-y-4 shadow-sm"
          >
            <h2 className="text-base font-bold text-stone-900 dark:text-stone-100">
              Add Source Profile
            </h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <label className="block space-y-1">
                <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                  Source Name
                </span>
                <input
                  type="text"
                  required
                  minLength={2}
                  value={newSrcName}
                  onChange={(e) => setNewSrcName(e.target.value)}
                  placeholder="e.g., PIB Odisha RSS"
                  className="w-full min-h-[42px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm"
                />
              </label>

              <label className="block space-y-1">
                <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                  Type
                </span>
                <select
                  value={newSrcType}
                  onChange={(e) => setNewSrcType(e.target.value as SourceType)}
                  className="w-full min-h-[42px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm"
                >
                  <option value="rss">RSS Feed</option>
                  <option value="webpage">Webpage</option>
                  <option value="search_query">Search Query</option>
                </select>
              </label>
            </div>

            <label className="block space-y-1">
              <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                URL or Search Query
              </span>
              <input
                type="text"
                required
                minLength={2}
                value={newSrcUrl}
                onChange={(e) => setNewSrcUrl(e.target.value)}
                placeholder="https://..."
                className="w-full min-h-[42px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm"
              />
            </label>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 items-end">
              <label className="block space-y-1">
                <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                  Default Topic (Optional)
                </span>
                <select
                  value={newSrcTopic}
                  onChange={(e) => setNewSrcTopic(e.target.value)}
                  className="w-full min-h-[42px] px-3 rounded-xl border border-stone-200 dark:border-stone-700 bg-cream-50 dark:bg-stone-800 text-sm"
                >
                  <option value="">Auto-resolve topic</option>
                  {flatTopics.map((t) => (
                    <option key={t.id} value={t.id}>
                      {t.title}
                    </option>
                  ))}
                </select>
              </label>

              <label className="flex items-center gap-2 min-h-[42px] text-sm font-medium cursor-pointer">
                <input
                  type="checkbox"
                  checked={newSrcIsCa}
                  onChange={(e) => setNewSrcIsCa(e.target.checked)}
                  className="w-4 h-4 accent-teal-700"
                />
                <span>Tag ingested cards as Current Affairs</span>
              </label>
            </div>

            <button
              type="submit"
              disabled={addingSource}
              className="min-h-[44px] px-5 rounded-xl text-sm font-semibold bg-teal-700 hover:bg-teal-800 text-white disabled:opacity-50"
            >
              {addingSource ? 'Adding…' : 'Add Source'}
            </button>
          </form>
        </div>
      )}

      {/* ===================================================================== */}
      {/* TAB 5: INVENTORY                                                      */}
      {/* ===================================================================== */}
      {tab === 'inventory' && (
        <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-5 space-y-4 shadow-sm">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-stone-900 dark:text-stone-100">
                Active Exam Inventory
              </h2>
              {inventory && (
                <p className="text-xs text-stone-500 dark:text-stone-400">
                  {inventory.exam_name} ({inventory.exam_id})
                </p>
              )}
            </div>
            <button
              type="button"
              onClick={() => {
                void loadInventory();
              }}
              className="min-h-[38px] px-3.5 rounded-xl text-xs font-semibold border border-stone-200 dark:border-stone-700"
            >
              Refresh
            </button>
          </div>

          {inventoryLoading || !inventory ? (
            <div className="h-32 rounded-xl bg-stone-100 dark:bg-stone-800 animate-pulse" />
          ) : (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {[
                { label: 'Published Cards', value: inventory.cards.published, accent: 'text-teal-700 dark:text-teal-400' },
                { label: 'Pending Review', value: inventory.cards.pending_review, accent: 'text-amber-600 dark:text-amber-400' },
                { label: 'Archived Cards', value: inventory.cards.archived, accent: 'text-stone-500' },
                { label: 'Total Cards', value: inventory.cards.total, accent: 'text-stone-900 dark:text-stone-100' },
                { label: 'PYQs', value: inventory.pyqs, accent: 'text-teal-700 dark:text-teal-400' },
                { label: 'Mock Attempts', value: inventory.mocks, accent: 'text-stone-900 dark:text-stone-100' },
                { label: 'Enabled Sources', value: inventory.enabled_sources, accent: 'text-emerald-700 dark:text-emerald-400' },
                { label: 'Syllabus Topics', value: inventory.topics, accent: 'text-stone-900 dark:text-stone-100' },
              ].map((item) => (
                <div
                  key={item.label}
                  className="rounded-xl bg-cream-50 dark:bg-stone-800/60 border border-stone-200/80 dark:border-stone-800 p-4"
                >
                  <div className="text-xs text-stone-500 dark:text-stone-400">{item.label}</div>
                  <div className={`text-2xl font-bold font-mono mt-1 ${item.accent}`}>
                    {item.value}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}
