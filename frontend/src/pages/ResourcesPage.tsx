import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { api, ApiError } from '../api/client';
import type {
  ResourceCost,
  ResourceCreateIn,
  ResourceDifficulty,
  ResourceLanguage,
  ResourceListOut,
  ResourceOut,
  ResourcePatchIn,
  ResourceType,
  SyllabusTreeNodeOut,
  UrlCheckOut,
} from '../api/types';
import { useAuth } from '../auth/AuthContext';
import { InfoTip } from '../components/InfoTip';
import { useActiveExam } from '../context/ExamContext';
import { formatPaperCode } from '../lib/format';
import { kvGet, kvSet } from '../offline/db';

const RESOURCE_TYPE_META: Record<
  string,
  { label: string; short: string; badgeClass: string; icon: string }
> = {
  youtube_video: {
    label: 'YouTube Video',
    short: 'Video',
    badgeClass:
      'bg-rose-50 text-rose-700 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800',
    icon: '▶',
  },
  youtube_playlist: {
    label: 'YouTube Playlist',
    short: 'Playlist',
    badgeClass:
      'bg-rose-50 text-rose-800 border-rose-200 dark:bg-rose-950/60 dark:text-rose-200 dark:border-rose-800',
    icon: '☰',
  },
  youtube_channel: {
    label: 'YouTube Channel',
    short: 'Channel',
    badgeClass:
      'bg-orange-50 text-orange-800 border-orange-200 dark:bg-orange-950/60 dark:text-orange-300 dark:border-orange-800',
    icon: '📺',
  },
  official_portal: {
    label: 'Official Govt / Board Portal',
    short: 'Official',
    badgeClass:
      'bg-sky-50 text-sky-800 border-sky-200 dark:bg-sky-950/60 dark:text-sky-300 dark:border-sky-800',
    icon: '🏛',
  },
  practice_portal: {
    label: 'Free Practice Portal',
    short: 'Practice',
    badgeClass:
      'bg-emerald-50 text-emerald-800 border-emerald-200 dark:bg-emerald-950/60 dark:text-emerald-300 dark:border-emerald-800',
    icon: '⚡',
  },
  book: {
    label: 'Standard Book',
    short: 'Book',
    badgeClass:
      'bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800',
    icon: '📖',
  },
  community_thread: {
    label: 'Reddit / Community Thread',
    short: 'Community',
    badgeClass:
      'bg-purple-50 text-purple-800 border-purple-200 dark:bg-purple-950/60 dark:text-purple-300 dark:border-purple-800',
    icon: '💬',
  },
  article_pdf: {
    label: 'Digital Archive / PDF / Site',
    short: 'Archive / PDF',
    badgeClass:
      'bg-teal-50 text-teal-800 border-teal-200 dark:bg-teal-950/60 dark:text-teal-300 dark:border-teal-800',
    icon: '📄',
  },
  personal_note: {
    label: 'Personal Note / Custom Link',
    short: 'My Note',
    badgeClass:
      'bg-indigo-50 text-indigo-800 border-indigo-200 dark:bg-indigo-950/60 dark:text-indigo-300 dark:border-indigo-800',
    icon: '📝',
  },
};

const ALL_RESOURCE_TYPES: ResourceType[] = [
  'youtube_video',
  'youtube_playlist',
  'youtube_channel',
  'official_portal',
  'practice_portal',
  'book',
  'community_thread',
  'article_pdf',
  'personal_note',
];

type SourceViewFilter = 'all' | 'curated' | 'mine' | 'bookmarked' | 'uncompleted' | 'completed';

interface FlatNode {
  id: string;
  parent_id: string | null;
  level: string;
  title: string;
  title_local: string | null;
  paper_code: string | null;
}

function flattenSyllabus(tree: SyllabusTreeNodeOut[]): Map<string, FlatNode> {
  const map = new Map<string, FlatNode>();
  const walk = (nodes: SyllabusTreeNodeOut[]) => {
    for (const n of nodes) {
      map.set(n.id, {
        id: n.id,
        parent_id: n.parent_id,
        level: n.level,
        title: n.title,
        title_local: n.title_local,
        paper_code: n.paper_code,
      });
      if (n.children.length > 0) walk(n.children);
    }
  };
  walk(tree);
  return map;
}

function verificationExplanation(r: ResourceOut): string {
  const meta = r.verified_meta;
  if (!r.is_verified || !meta) {
    return 'Added manually by you without automated link verification. You can edit or verify the link anytime.';
  }
  const checked = meta.checked_at ? ` on ${meta.checked_at}` : '';
  if (meta.method === 'youtube_oembed') {
    const author = meta.resolved_author ? ` by ${meta.resolved_author}` : '';
    const resolvedTitle = meta.resolved_title ? ` ("${meta.resolved_title}")` : '';
    return `Verified live via official YouTube oEmbed API (HTTP 200)${checked}: confirmed public resource${resolvedTitle}${author}.`;
  }
  if (meta.method === 'http_get') {
    return `Verified live via HTTP ${meta.http_status ?? 200} check${checked} against the target domain.`;
  }
  if (meta.method === 'standard_textbook_reference') {
    return `Verified standard competitive exam textbook reference${checked} — consensus recommendation across OPSC/UPSC/SSC aspirant communities.`;
  }
  return `Verified resource${checked}.`;
}

interface ResourceFormState {
  id: number | null;
  paperCode: string;
  subjectId: string;
  topicId: string;
  title: string;
  resourceType: ResourceType;
  url: string;
  authorOrSource: string;
  description: string;
  language: ResourceLanguage;
  cost: ResourceCost;
  difficulty: ResourceDifficulty;
  tagsText: string;
  userNotes: string;
  userRating: number | null;
  isBookmarked: boolean;
  verifyUrlNow: boolean;
}

function defaultFormState(): ResourceFormState {
  return {
    id: null,
    paperCode: 'paper_1',
    subjectId: '',
    topicId: '',
    title: '',
    resourceType: 'youtube_video',
    url: '',
    authorOrSource: '',
    description: '',
    language: 'English',
    cost: 'free',
    difficulty: 'all',
    tagsText: '',
    userNotes: '',
    userRating: null,
    isBookmarked: false,
    verifyUrlNow: false,
  };
}

export function ResourcesPage() {
  const { role } = useAuth();
  const { exam } = useActiveExam();
  const [searchParams, setSearchParams] = useSearchParams();

  const [syllabus, setSyllabus] = useState<SyllabusTreeNodeOut[]>([]);
  const [allResources, setAllResources] = useState<ResourceOut[]>([]);
  const [loading, setLoading] = useState(true);
  const [offlineFallback, setOfflineFallback] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  // Filters
  const [selectedPaper, setSelectedPaper] = useState<string>(
    () => searchParams.get('paper') || ''
  );
  const [selectedSubject, setSelectedSubject] = useState<string>('');
  const [selectedTopic, setSelectedTopic] = useState<string>('');
  const [includeInherited, setIncludeInherited] = useState<boolean>(true);
  const [sourceFilter, setSourceFilter] = useState<SourceViewFilter>(
    () => (searchParams.get('filter') as SourceViewFilter) || 'all'
  );
  const [formatFilter, setFormatFilter] = useState<string>('');
  const [languageFilter, setLanguageFilter] = useState<string>('');
  const [searchQuery, setSearchQuery] = useState<string>('');

  // Personal Note inline editor state
  const [openNoteId, setOpenNoteId] = useState<number | null>(null);
  const [draftNote, setDraftNote] = useState<string>('');
  const [draftRating, setDraftRating] = useState<number | null>(null);
  const [savingNoteId, setSavingNoteId] = useState<number | null>(null);

  // Add / Edit Modal state
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState<ResourceFormState>(defaultFormState);
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [checkingUrl, setCheckingUrl] = useState(false);
  const [urlCheckResult, setUrlCheckResult] = useState<UrlCheckOut | null>(null);

  // Delete confirm state
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null);

  const flatNodes = useMemo(() => flattenSyllabus(syllabus), [syllabus]);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [tree, resData] = await Promise.all([
        api<SyllabusTreeNodeOut[]>('/syllabus'),
        api<ResourceListOut>('/resources'),
      ]);
      setSyllabus(tree);
      setAllResources(resData.items);
      setOfflineFallback(false);
      await kvSet('resourcesSnapshot', resData);
    } catch (err) {
      const cached = await kvGet<ResourceListOut>('resourcesSnapshot');
      if (cached) {
        setAllResources(cached.items);
        setOfflineFallback(true);
      } else {
        setError(err instanceof ApiError ? err.message : 'Unable to load study resources.');
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  // Apply ?node=<id> deep-link once syllabus is loaded
  useEffect(() => {
    const nodeParam = searchParams.get('node');
    if (!nodeParam || flatNodes.size === 0) return;

    let target = flatNodes.get(nodeParam);
    if (!target && exam?.id) {
      target = flatNodes.get(`${exam.id}:${nodeParam}`);
    }
    if (!target) return;

    if (target.level === 'paper') {
      setSelectedPaper(target.paper_code || '');
      setSelectedSubject('');
      setSelectedTopic('');
    } else if (target.level === 'subject') {
      setSelectedPaper(target.paper_code || '');
      setSelectedSubject(target.id);
      setSelectedTopic('');
    } else {
      setSelectedPaper(target.paper_code || '');
      setSelectedSubject(target.parent_id || '');
      setSelectedTopic(target.id);
    }
  }, [searchParams, flatNodes, exam?.id]);

  // Derived paper / subject / topic lists
  const availableSubjects = useMemo(() => {
    const list: SyllabusTreeNodeOut[] = [];
    for (const p of syllabus) {
      if (selectedPaper && p.paper_code !== selectedPaper) continue;
      for (const s of p.children) list.push(s);
    }
    return list;
  }, [syllabus, selectedPaper]);

  const availableTopics = useMemo(() => {
    if (!selectedSubject) return [];
    for (const p of syllabus) {
      for (const s of p.children) {
        if (s.id === selectedSubject) return s.children;
      }
    }
    return [];
  }, [syllabus, selectedSubject]);

  // Live summary counts over all resources
  const summaryCounts = useMemo(() => {
    let curatedVerified = 0;
    let userAdded = 0;
    let bookmarked = 0;
    let completed = 0;
    const byPaper: Record<string, number> = {};
    for (const r of allResources) {
      if (r.is_curated && r.is_verified) curatedVerified += 1;
      if (!r.is_curated) userAdded += 1;
      if (r.is_bookmarked) bookmarked += 1;
      if (r.is_completed) completed += 1;
      if (r.paper_code) byPaper[r.paper_code] = (byPaper[r.paper_code] ?? 0) + 1;
    }
    return {
      total: allResources.length,
      curatedVerified,
      userAdded,
      bookmarked,
      completed,
      byPaper,
    };
  }, [allResources]);

  // Client-side hierarchical + attribute filtering
  const filteredResources = useMemo(() => {
    const needle = searchQuery.trim().toLowerCase();
    const subjectChildTopicIds = new Set<string>();
    let selectedTopicParentId: string | null = null;
    let selectedTopicPaperNodeId: string | null = null;

    if (selectedSubject) {
      for (const t of availableTopics) subjectChildTopicIds.add(t.id);
    }
    if (selectedTopic) {
      const tNode = flatNodes.get(selectedTopic);
      selectedTopicParentId = tNode?.parent_id ?? null;
      if (selectedTopicParentId) {
        selectedTopicPaperNodeId = flatNodes.get(selectedTopicParentId)?.parent_id ?? null;
      }
    }

    const out: Array<ResourceOut & { _direct: boolean }> = [];
    for (const r of allResources) {
      let isDirect = true;

      if (selectedTopic) {
        if (r.node_id === selectedTopic) {
          isDirect = true;
        } else if (
          includeInherited &&
          (r.node_id === selectedTopicParentId || r.node_id === selectedTopicPaperNodeId)
        ) {
          isDirect = false;
        } else {
          continue;
        }
      } else if (selectedSubject) {
        const subjNode = flatNodes.get(selectedSubject);
        if (r.node_id === selectedSubject || subjectChildTopicIds.has(r.node_id)) {
          isDirect = true;
        } else if (includeInherited && subjNode?.parent_id && r.node_id === subjNode.parent_id) {
          isDirect = false;
        } else {
          continue;
        }
      } else if (selectedPaper) {
        if (r.paper_code !== selectedPaper) continue;
      }

      if (sourceFilter === 'curated' && !r.is_curated) continue;
      if (sourceFilter === 'mine' && r.is_curated) continue;
      if (sourceFilter === 'bookmarked' && !r.is_bookmarked) continue;
      if (sourceFilter === 'completed' && !r.is_completed) continue;
      if (sourceFilter === 'uncompleted' && r.is_completed) continue;

      if (formatFilter) {
        if (formatFilter === 'youtube_all') {
          if (!r.resource_type.startsWith('youtube_')) continue;
        } else if (r.resource_type !== formatFilter) {
          continue;
        }
      }

      if (languageFilter && r.language.toLowerCase() !== languageFilter.toLowerCase()) {
        continue;
      }

      if (needle) {
        const hay = [
          r.title,
          r.author_or_source,
          r.description,
          r.community_note ?? '',
          r.user_notes ?? '',
          r.node_title,
          r.node_title_local ?? '',
          r.subject_title,
          ...r.tags,
        ]
          .join(' ')
          .toLowerCase();
        if (!hay.includes(needle)) continue;
      }

      out.push({ ...r, _direct: isDirect });
    }

    out.sort((a, b) => {
      if (a._direct !== b._direct) return a._direct ? -1 : 1;
      if (a.is_bookmarked !== b.is_bookmarked) return a.is_bookmarked ? -1 : 1;
      if (a.is_curated !== b.is_curated) return a.is_curated ? -1 : 1;
      if (a.is_curated && b.is_curated) return a.order_index - b.order_index;
      return b.created_at.localeCompare(a.created_at);
    });
    return out;
  }, [
    allResources,
    selectedPaper,
    selectedSubject,
    selectedTopic,
    includeInherited,
    sourceFilter,
    formatFilter,
    languageFilter,
    searchQuery,
    availableTopics,
    flatNodes,
  ]);

  const updateLocalResource = (updated: ResourceOut) => {
    setAllResources((prev) => {
      const next = prev.map((r) => (r.id === updated.id ? updated : r));
      void kvSet('resourcesSnapshot', {
        items: next,
        counts: {
          total: next.length,
          curated_verified: next.filter((x) => x.is_curated && x.is_verified).length,
          user_added: next.filter((x) => !x.is_curated).length,
          bookmarked: next.filter((x) => x.is_bookmarked).length,
          completed: next.filter((x) => x.is_completed).length,
          by_paper: {},
          by_type: {},
        },
      });
      return next;
    });
  };

  const handleQuickPatch = async (id: number, patch: ResourcePatchIn, successMsg?: string) => {
    try {
      const updated = await api<ResourceOut>(`/resources/${id}`, {
        method: 'PATCH',
        body: patch,
      });
      updateLocalResource(updated);
      if (successMsg) setNotice(successMsg);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Failed to update resource.');
    }
  };

  const handleOpenNoteEditor = (r: ResourceOut) => {
    if (openNoteId === r.id) {
      setOpenNoteId(null);
      return;
    }
    setOpenNoteId(r.id);
    setDraftNote(r.user_notes || '');
    setDraftRating(r.user_rating);
  };

  const handleSaveNote = async (id: number) => {
    setSavingNoteId(id);
    try {
      await handleQuickPatch(
        id,
        { user_notes: draftNote, user_rating: draftRating },
        'Saved your note & rating.'
      );
      setOpenNoteId(null);
    } finally {
      setSavingNoteId(null);
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api(`/resources/${id}`, { method: 'DELETE' });
      setAllResources((prev) => prev.filter((r) => r.id !== id));
      setConfirmDeleteId(null);
      setNotice('Resource deleted.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to delete resource.');
    }
  };

  // Modal helpers
  const formSubjects = useMemo(() => {
    const paper = syllabus.find((p) => p.paper_code === form.paperCode) ?? syllabus[0];
    return paper?.children ?? [];
  }, [syllabus, form.paperCode]);

  const formTopics = useMemo(() => {
    const subj = formSubjects.find((s) => s.id === form.subjectId);
    return subj?.children ?? [];
  }, [formSubjects, form.subjectId]);

  const openAddModal = () => {
    const basePaper = selectedPaper || syllabus[0]?.paper_code || 'paper_1';
    const paperObj = syllabus.find((p) => p.paper_code === basePaper) ?? syllabus[0];
    const baseSubj = selectedSubject || paperObj?.children[0]?.id || '';
    setForm({
      ...defaultFormState(),
      paperCode: basePaper,
      subjectId: baseSubj,
      topicId: selectedTopic || '',
    });
    setFormError(null);
    setUrlCheckResult(null);
    setModalOpen(true);
  };

  const openEditModal = (r: ResourceOut) => {
    const node = flatNodes.get(r.node_id);
    let subjId = '';
    let topicId = '';
    if (node?.level === 'topic') {
      topicId = node.id;
      subjId = node.parent_id || '';
    } else if (node?.level === 'subject') {
      subjId = node.id;
    }
    setForm({
      id: r.id,
      paperCode: r.paper_code || 'paper_1',
      subjectId: subjId,
      topicId,
      title: r.title,
      resourceType: (ALL_RESOURCE_TYPES.includes(r.resource_type as ResourceType)
        ? r.resource_type
        : 'personal_note') as ResourceType,
      url: r.url || '',
      authorOrSource: r.author_or_source || '',
      description: r.description || '',
      language: (['English', 'Odia', 'Hindi', 'Bilingual'].includes(r.language)
        ? r.language
        : 'English') as ResourceLanguage,
      cost: (['free', 'freemium', 'paid'].includes(r.cost) ? r.cost : 'free') as ResourceCost,
      difficulty: (['beginner', 'exam_level', 'revision', 'all'].includes(r.difficulty)
        ? r.difficulty
        : 'all') as ResourceDifficulty,
      tagsText: r.tags.join(', '),
      userNotes: r.user_notes || '',
      userRating: r.user_rating,
      isBookmarked: r.is_bookmarked,
      verifyUrlNow: false,
    });
    setFormError(null);
    setUrlCheckResult(null);
    setModalOpen(true);
  };

  const handleVerifyUrlInModal = async () => {
    const trimmed = form.url.trim();
    if (!trimmed) {
      setFormError('Paste an http:// or https:// URL first to verify.');
      return;
    }
    setCheckingUrl(true);
    setFormError(null);
    setUrlCheckResult(null);
    try {
      const res = await api<UrlCheckOut>('/resources/check-url', {
        method: 'POST',
        body: { url: trimmed },
      });
      setUrlCheckResult(res);
      setForm((prev) => ({
        ...prev,
        title: prev.title.trim() || res.suggested_title || prev.title,
        authorOrSource: prev.authorOrSource.trim() || res.suggested_author || prev.authorOrSource,
        resourceType: (ALL_RESOURCE_TYPES.includes(res.detected_type as ResourceType)
          ? res.detected_type
          : prev.resourceType) as ResourceType,
        verifyUrlNow: res.reachable,
      }));
    } catch (err) {
      setFormError(
        err instanceof ApiError ? err.message : 'Unable to check URL right now. You can still save manually.'
      );
    } finally {
      setCheckingUrl(false);
    }
  };

  const handleSubmitModal = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);

    const paperNode = syllabus.find((p) => p.paper_code === form.paperCode);
    const targetNodeId = form.topicId || form.subjectId || paperNode?.id || '';
    if (!targetNodeId) {
      setFormError('Please select a Paper, Subject, or Topic to attach this resource.');
      return;
    }
    if (form.title.trim().length < 2) {
      setFormError('Please enter a descriptive title (at least 2 characters).');
      return;
    }

    const tags = form.tagsText
      .split(',')
      .map((t) => t.trim())
      .filter(Boolean);

    setSubmitting(true);
    try {
      if (form.id === null) {
        const payload: ResourceCreateIn = {
          node_id: targetNodeId,
          title: form.title.trim(),
          resource_type: form.resourceType,
          url: form.url.trim() || null,
          author_or_source: form.authorOrSource.trim(),
          description: form.description.trim(),
          language: form.language,
          cost: form.cost,
          difficulty: form.difficulty,
          tags,
          user_notes: form.userNotes.trim(),
          user_rating: form.userRating,
          is_bookmarked: form.isBookmarked,
          verify_url_now: Boolean(form.url.trim() && form.verifyUrlNow),
        };
        const created = await api<ResourceOut>('/resources', {
          method: 'POST',
          body: payload,
        });
        setAllResources((prev) => [created, ...prev]);
        setNotice(`Added "${created.title}" to your Resource Hub.`);
      } else {
        const patch: ResourcePatchIn = {
          node_id: targetNodeId,
          title: form.title.trim(),
          resource_type: form.resourceType,
          url: form.url.trim() || null,
          author_or_source: form.authorOrSource.trim(),
          description: form.description.trim(),
          language: form.language,
          cost: form.cost,
          difficulty: form.difficulty,
          tags,
          user_notes: form.userNotes.trim(),
          user_rating: form.userRating,
          is_bookmarked: form.isBookmarked,
        };
        const updated = await api<ResourceOut>(`/resources/${form.id}`, {
          method: 'PATCH',
          body: patch,
        });
        updateLocalResource(updated);
        setNotice(`Updated "${updated.title}".`);
      }
      setModalOpen(false);
    } catch (err) {
      setFormError(err instanceof ApiError ? err.message : 'Could not save resource.');
    } finally {
      setSubmitting(false);
    }
  };

  const resetFilters = () => {
    setSelectedPaper('');
    setSelectedSubject('');
    setSelectedTopic('');
    setSourceFilter('all');
    setFormatFilter('');
    setLanguageFilter('');
    setSearchQuery('');
    setSearchParams({});
  };

  const hasActiveFilters = Boolean(
    selectedPaper ||
      selectedSubject ||
      selectedTopic ||
      sourceFilter !== 'all' ||
      formatFilter ||
      languageFilter ||
      searchQuery.trim()
  );

  return (
    <div className="space-y-5">
      {/* Header & Top Action Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-stone-900 dark:text-stone-50 inline-flex items-center gap-2">
            <span>Verified Resource Hub</span>
            <InfoTip
              title="Verified Resource Hub"
              align="left"
              text="Every curated YouTube video, playlist, channel, and official portal here was vetted across aspirant communities (r/OPSCaspirants, r/Odisha, r/UPSC, r/SSC) and verified via live HTTP / YouTube oEmbed checks. Use '+ Add My Resource' to save your own links, books, or study notes under any paper, subject, or topic."
            />
          </h1>
          <p className="text-xs sm:text-sm text-stone-500 dark:text-stone-400 mt-0.5">
            Navigate verified YouTube masterclasses, official Odisha &amp; Govt portals, free practice sites, books, and your own saved resources by Paper, Subject &amp; Topic.
          </p>
        </div>

        <button
          type="button"
          onClick={openAddModal}
          className="inline-flex items-center justify-center gap-2 min-h-[44px] px-4 rounded-xl bg-teal-700 hover:bg-teal-800 text-white text-sm font-semibold shadow-sm transition-colors shrink-0"
        >
          <span>+ Add My Resource</span>
        </button>
      </div>

      {/* KPI Summary Strip */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="rounded-xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-3.5 shadow-sm">
          <div className="text-[11px] font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400">
            Verified Curated
          </div>
          <div className="text-2xl font-bold font-mono text-emerald-700 dark:text-emerald-400 mt-0.5">
            {summaryCounts.curatedVerified}
          </div>
        </div>
        <div className="rounded-xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-3.5 shadow-sm">
          <div className="text-[11px] font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400">
            My Resources
          </div>
          <div className="text-2xl font-bold font-mono text-indigo-700 dark:text-indigo-400 mt-0.5">
            {summaryCounts.userAdded}
          </div>
        </div>
        <div className="rounded-xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-3.5 shadow-sm">
          <div className="text-[11px] font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400">
            Saved ★
          </div>
          <div className="text-2xl font-bold font-mono text-amber-700 dark:text-amber-400 mt-0.5">
            {summaryCounts.bookmarked}
          </div>
        </div>
        <div className="rounded-xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-3.5 shadow-sm">
          <div className="text-[11px] font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400">
            Studied ✓
          </div>
          <div className="text-2xl font-bold font-mono text-teal-700 dark:text-teal-400 mt-0.5">
            {summaryCounts.completed}
          </div>
        </div>
      </div>

      {/* Feedback banners */}
      {offlineFallback && (
        <div className="rounded-xl px-4 py-2.5 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 text-xs text-amber-900 dark:text-amber-200">
          Showing cached resources from IndexedDB (offline mode). Reconnect to add or edit resources.
        </div>
      )}
      {notice && (
        <div className="rounded-xl px-4 py-2.5 bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800 text-xs sm:text-sm text-emerald-900 dark:text-emerald-200 flex items-center justify-between gap-2">
          <span>{notice}</span>
          <button
            type="button"
            onClick={() => setNotice(null)}
            className="text-xs font-semibold hover:underline"
          >
            Dismiss
          </button>
        </div>
      )}
      {error && (
        <div className="rounded-xl px-4 py-2.5 bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-xs sm:text-sm text-rose-800 dark:text-rose-200 flex items-center justify-between gap-2">
          <span>{error}</span>
          <button
            type="button"
            onClick={() => setError(null)}
            className="text-xs font-semibold hover:underline"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Navigation & Filter Panel */}
      <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-4 sm:p-5 space-y-4 shadow-sm">
        {/* Paper Pills */}
        <div className="space-y-2">
          <div className="flex items-center justify-between gap-2">
            <div className="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400">
              <span>Filter by Paper</span>
              <InfoTip
                title="Syllabus-Scoped Navigation"
                align="left"
                text="Pick a Paper, Subject, or specific Topic to narrow resources. When viewing a specific Topic, parent Subject playlists and textbooks stay visible below as 'Subject-Wide Core' so every topic has full study coverage."
              />
            </div>
            {hasActiveFilters && (
              <button
                type="button"
                onClick={resetFilters}
                className="text-xs font-semibold text-teal-700 dark:text-teal-400 hover:underline"
              >
                Reset Filters
              </button>
            )}
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => {
                setSelectedPaper('');
                setSelectedSubject('');
                setSelectedTopic('');
                setSearchParams({});
              }}
              className={`min-h-[38px] px-3.5 rounded-xl text-xs font-semibold border transition-colors ${
                selectedPaper === ''
                  ? 'bg-teal-700 text-white border-teal-700 shadow-sm'
                  : 'bg-cream-50 dark:bg-stone-800 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200 hover:border-teal-500'
              }`}
            >
              All Papers ({summaryCounts.total})
            </button>
            {syllabus.map((p) => {
              const code = p.paper_code || '';
              const active = selectedPaper === code;
              const cnt = summaryCounts.byPaper[code] ?? 0;
              return (
                <button
                  key={p.id}
                  type="button"
                  onClick={() => {
                    setSelectedPaper(code);
                    setSelectedSubject('');
                    setSelectedTopic('');
                    setSearchParams(code ? { paper: code } : {});
                  }}
                  className={`min-h-[38px] px-3.5 rounded-xl text-xs font-semibold border transition-colors ${
                    active
                      ? 'bg-teal-700 text-white border-teal-700 shadow-sm'
                      : 'bg-cream-50 dark:bg-stone-800 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200 hover:border-teal-500'
                  }`}
                >
                  {formatPaperCode(code)} ({cnt})
                </button>
              );
            })}
          </div>
        </div>

        {/* Cascading Subject + Topic + Search */}
        <div className="grid grid-cols-1 md:grid-cols-12 gap-3">
          <div className="md:col-span-4 space-y-1">
            <label
              htmlFor="res-subject-select"
              className="block text-[11px] font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400"
            >
              Subject
            </label>
            <select
              id="res-subject-select"
              value={selectedSubject}
              onChange={(e) => {
                const nextSubj = e.target.value;
                setSelectedSubject(nextSubj);
                setSelectedTopic('');
                if (nextSubj) {
                  const sNode = flatNodes.get(nextSubj);
                  if (sNode?.paper_code) setSelectedPaper(sNode.paper_code);
                  setSearchParams({ node: nextSubj });
                } else {
                  setSearchParams(selectedPaper ? { paper: selectedPaper } : {});
                }
              }}
              className="w-full min-h-[42px] px-3 rounded-xl text-xs sm:text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
            >
              <option value="">All Subjects ({availableSubjects.length})</option>
              {availableSubjects.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.title}
                  {s.title_local ? ` (${s.title_local})` : ''}
                </option>
              ))}
            </select>
          </div>

          <div className="md:col-span-4 space-y-1">
            <label
              htmlFor="res-topic-select"
              className="block text-[11px] font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400"
            >
              Specific Topic
            </label>
            <select
              id="res-topic-select"
              value={selectedTopic}
              disabled={!selectedSubject}
              onChange={(e) => {
                const nextTopic = e.target.value;
                setSelectedTopic(nextTopic);
                if (nextTopic) {
                  setSearchParams({ node: nextTopic });
                } else if (selectedSubject) {
                  setSearchParams({ node: selectedSubject });
                }
              }}
              className="w-full min-h-[42px] px-3 rounded-xl text-xs sm:text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 disabled:opacity-50 focus:outline-none focus:ring-2 focus:ring-teal-600"
            >
              <option value="">
                {selectedSubject ? `All Topics (${availableTopics.length})` : 'Select a subject first'}
              </option>
              {availableTopics.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.title}
                  {t.title_local ? ` (${t.title_local})` : ''}
                </option>
              ))}
            </select>
          </div>

          <div className="md:col-span-4 space-y-1">
            <label
              htmlFor="res-search-input"
              className="block text-[11px] font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400"
            >
              Search Creator, Book, or Topic
            </label>
            <input
              id="res-search-input"
              type="search"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="e.g. Laxmidhar, Mail Merge, Odisha, VLOOKUP..."
              className="w-full min-h-[42px] px-3 rounded-xl text-xs sm:text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
            />
          </div>
        </div>

        {/* Source Chips + Format / Language / Inherited Controls */}
        <div className="flex flex-wrap items-center justify-between gap-3 pt-1 border-t border-stone-100 dark:border-stone-800">
          <div className="flex flex-wrap items-center gap-1.5">
            {(
              [
                ['all', 'All'],
                ['curated', 'Verified Curated'],
                ['mine', 'My Resources'],
                ['bookmarked', 'Saved ★'],
                ['uncompleted', 'To Study'],
                ['completed', 'Studied ✓'],
              ] as Array<[SourceViewFilter, string]>
            ).map(([key, label]) => (
              <button
                key={key}
                type="button"
                onClick={() => setSourceFilter(key)}
                className={`px-2.5 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
                  sourceFilter === key
                    ? 'bg-stone-900 text-white dark:bg-stone-100 dark:text-stone-900'
                    : 'bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300 hover:bg-stone-200 dark:hover:bg-stone-700'
                }`}
              >
                {label}
              </button>
            ))}
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <select
              aria-label="Filter by format"
              value={formatFilter}
              onChange={(e) => setFormatFilter(e.target.value)}
              className="h-9 px-2.5 rounded-lg text-xs font-medium bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-800 dark:text-stone-200"
            >
              <option value="">All Formats</option>
              <option value="youtube_all">All YouTube (Videos/Playlists/Channels)</option>
              {ALL_RESOURCE_TYPES.map((t) => (
                <option key={t} value={t}>
                  {RESOURCE_TYPE_META[t].label}
                </option>
              ))}
            </select>

            <select
              aria-label="Filter by language"
              value={languageFilter}
              onChange={(e) => setLanguageFilter(e.target.value)}
              className="h-9 px-2.5 rounded-lg text-xs font-medium bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-800 dark:text-stone-200"
            >
              <option value="">All Languages</option>
              <option value="English">English</option>
              <option value="Odia">Odia (ଓଡ଼ିଆ)</option>
              <option value="Hindi">Hindi</option>
              <option value="Bilingual">Bilingual</option>
            </select>

            {(selectedTopic || selectedSubject) && (
              <div className="inline-flex items-center gap-1.5 text-xs text-stone-600 dark:text-stone-300">
                <label className="inline-flex items-center gap-1.5 cursor-pointer select-none">
                  <input
                    type="checkbox"
                    checked={includeInherited}
                    onChange={(e) => setIncludeInherited(e.target.checked)}
                    className="w-4 h-4 rounded accent-teal-700"
                  />
                  <span>Include Subject-Wide Core</span>
                </label>
                <InfoTip
                  title="Subject-Wide Core Resources"
                  align="right"
                  text="Keeps foundational subject textbooks, official portals, and full-syllabus playlists visible when you filter down to an individual sub-topic."
                />
              </div>
            )}
          </div>
        </div>
      </section>

      {/* Results Header */}
      <div className="flex items-center justify-between text-xs text-stone-500 dark:text-stone-400 px-1">
        <span>
          Showing <strong className="text-stone-900 dark:text-stone-100">{filteredResources.length}</strong>{' '}
          {filteredResources.length === 1 ? 'resource' : 'resources'}
        </span>
        <span>Click ★ to save favorites or add personal timestamps/notes on any card.</span>
      </div>

      {/* Resource Cards Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 animate-pulse">
          {[1, 2, 3, 4].map((i) => (
            <div
              key={i}
              className="h-48 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800"
            />
          ))}
        </div>
      ) : filteredResources.length === 0 ? (
        <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 p-8 text-center space-y-3">
          <p className="text-sm font-semibold text-stone-800 dark:text-stone-200">
            No resources match your current filters.
          </p>
          <p className="text-xs text-stone-500 dark:text-stone-400">
            Try clearing filters or add your own verified YouTube playlist, PDF, or book under this topic.
          </p>
          <div className="flex flex-wrap items-center justify-center gap-2 pt-1">
            {hasActiveFilters && (
              <button
                type="button"
                onClick={resetFilters}
                className="min-h-[40px] px-4 rounded-xl border border-stone-300 dark:border-stone-700 text-xs font-semibold text-stone-700 dark:text-stone-200 hover:bg-stone-100 dark:hover:bg-stone-800"
              >
                Clear All Filters
              </button>
            )}
            <button
              type="button"
              onClick={openAddModal}
              className="min-h-[40px] px-4 rounded-xl bg-teal-700 hover:bg-teal-800 text-white text-xs font-semibold"
            >
              + Add My Resource Here
            </button>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filteredResources.map((r) => {
            const meta = RESOURCE_TYPE_META[r.resource_type] ?? RESOURCE_TYPE_META.personal_note;
            const canEditOrDelete = !r.is_curated || role === 'admin';
            const noteOpen = openNoteId === r.id;

            return (
              <article
                key={r.id}
                className={`rounded-2xl bg-white dark:bg-stone-900 border p-4 sm:p-5 flex flex-col justify-between gap-3.5 shadow-sm transition-colors ${
                  r.is_completed
                    ? 'border-emerald-200/90 dark:border-emerald-900/70'
                    : 'border-stone-200/90 dark:border-stone-800'
                }`}
              >
                <div className="space-y-2.5">
                  {/* Badges row */}
                  <div className="flex flex-wrap items-center gap-1.5">
                    <span
                      className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-semibold border ${meta.badgeClass}`}
                    >
                      <span aria-hidden="true">{meta.icon}</span>
                      <span>{meta.short}</span>
                    </span>

                    {r.is_verified ? (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-semibold bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
                        <span>✓ Verified</span>
                        <InfoTip
                          title="Verification Evidence"
                          align="left"
                          text={verificationExplanation(r)}
                        />
                      </span>
                    ) : (
                      <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300 border border-stone-200 dark:border-stone-700">
                        Unverified
                      </span>
                    )}

                    {!r.is_curated && (
                      <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-semibold bg-indigo-50 dark:bg-indigo-950/60 text-indigo-800 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800">
                        My Resource
                      </span>
                    )}

                    {!r._direct && (
                      <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-medium bg-amber-50 dark:bg-amber-950/50 text-amber-800 dark:text-amber-300 border border-amber-200 dark:border-amber-800">
                        Subject-Wide Core
                      </span>
                    )}

                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-medium bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300">
                      {r.language}
                    </span>

                    <span className="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-medium bg-cream-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300 capitalize">
                      {r.cost}
                    </span>
                  </div>

                  {/* Title & Creator */}
                  <div>
                    <h2 className="text-sm sm:text-base font-bold text-stone-900 dark:text-stone-50 leading-snug">
                      {r.title}
                    </h2>
                    {r.author_or_source && (
                      <p className="text-xs font-medium text-teal-800 dark:text-teal-300 mt-0.5">
                        {r.author_or_source}
                      </p>
                    )}
                  </div>

                  {/* Syllabus Breadcrumb + Quick Drill Jump Links */}
                  <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-stone-500 dark:text-stone-400">
                    <div className="flex flex-wrap items-center gap-1 min-w-0">
                      {r.paper_code && (
                        <span className="font-semibold text-stone-700 dark:text-stone-300">
                          {formatPaperCode(r.paper_code)}
                        </span>
                      )}
                      {r.subject_title && r.node_level === 'topic' && (
                        <>
                          <span>·</span>
                          <span className="truncate">{r.subject_title}</span>
                        </>
                      )}
                      <span>·</span>
                      <span className="font-medium text-stone-800 dark:text-stone-200">
                        {r.node_title}
                        {r.node_title_local ? ` (${r.node_title_local})` : ''}
                      </span>
                    </div>

                    {r.node_level === 'topic' && (
                      <div className="flex items-center gap-1.5 shrink-0">
                        <Link
                          to={`/cards?mode=all&topic=${encodeURIComponent(r.node_id)}`}
                          className="px-1.5 py-0.5 rounded bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300 font-semibold hover:underline"
                        >
                          Cards
                        </Link>
                        <Link
                          to={`/pyqs?topic=${encodeURIComponent(r.node_id)}`}
                          className="px-1.5 py-0.5 rounded bg-stone-100 dark:bg-stone-800 text-stone-700 dark:text-stone-300 font-semibold hover:underline"
                        >
                          PYQs
                        </Link>
                      </div>
                    )}
                  </div>

                  {/* Description */}
                  {r.description && (
                    <p className="text-xs sm:text-sm text-stone-700 dark:text-stone-300 leading-relaxed">
                      {r.description}
                    </p>
                  )}

                  {/* Community / Verification Consensus Note */}
                  {r.community_note && (
                    <div className="rounded-xl bg-cream-50 dark:bg-stone-800/60 border border-stone-200/80 dark:border-stone-700/80 px-3 py-2 text-xs text-stone-700 dark:text-stone-300">
                      <span className="font-semibold text-teal-800 dark:text-teal-300">
                        Aspirant &amp; Verification Note:{' '}
                      </span>
                      {r.community_note}
                    </div>
                  )}

                  {/* Personal Note / Rating Preview */}
                  {(r.user_notes || r.user_rating) && !noteOpen && (
                    <div className="rounded-xl bg-indigo-50/60 dark:bg-indigo-950/30 border border-indigo-200/80 dark:border-indigo-900/70 px-3 py-2 text-xs text-indigo-950 dark:text-indigo-200 space-y-1">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-semibold">My Note</span>
                        {r.user_rating && (
                          <span className="font-mono text-amber-600 dark:text-amber-400">
                            {'★'.repeat(r.user_rating)}
                            {'☆'.repeat(5 - r.user_rating)}
                          </span>
                        )}
                      </div>
                      {r.user_notes && <p className="whitespace-pre-wrap">{r.user_notes}</p>}
                    </div>
                  )}

                  {/* Inline Personal Notes & Rating Editor */}
                  {noteOpen && (
                    <div className="rounded-xl bg-cream-50 dark:bg-stone-800/80 border border-stone-200 dark:border-stone-700 p-3 space-y-2.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-stone-700 dark:text-stone-200">
                          Personal Rating
                        </span>
                        <div className="flex items-center gap-1">
                          {[1, 2, 3, 4, 5].map((star) => (
                            <button
                              key={star}
                              type="button"
                              aria-label={`Rate ${star} stars`}
                              onClick={() =>
                                setDraftRating((prev) => (prev === star ? null : star))
                              }
                              className={`w-7 h-7 rounded-md text-sm transition-colors ${
                                (draftRating ?? 0) >= star
                                  ? 'text-amber-500 bg-amber-50 dark:bg-amber-950/50'
                                  : 'text-stone-400 hover:text-amber-500'
                              }`}
                            >
                              ★
                            </button>
                          ))}
                        </div>
                      </div>
                      <textarea
                        rows={2}
                        value={draftNote}
                        onChange={(e) => setDraftNote(e.target.value)}
                        placeholder="Add personal timestamps, chapter numbers, or key takeaways..."
                        className="w-full px-2.5 py-2 rounded-lg text-xs bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                      />
                      <div className="flex items-center justify-end gap-2">
                        <button
                          type="button"
                          onClick={() => setOpenNoteId(null)}
                          className="px-2.5 py-1.5 rounded-lg text-xs font-medium text-stone-600 dark:text-stone-300 hover:bg-stone-200/70 dark:hover:bg-stone-700"
                        >
                          Cancel
                        </button>
                        <button
                          type="button"
                          disabled={savingNoteId === r.id}
                          onClick={() => void handleSaveNote(r.id)}
                          className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-teal-700 hover:bg-teal-800 text-white disabled:opacity-50"
                        >
                          {savingNoteId === r.id ? 'Saving...' : 'Save Note'}
                        </button>
                      </div>
                    </div>
                  )}
                </div>

                {/* Card Footer Actions */}
                <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-stone-100 dark:border-stone-800">
                  <div className="flex flex-wrap items-center gap-1.5">
                    {r.url && (
                      <a
                        href={r.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 min-h-[36px] px-3 rounded-lg bg-teal-700 hover:bg-teal-800 text-white text-xs font-semibold transition-colors"
                      >
                        <span>Open ↗</span>
                      </a>
                    )}

                    <button
                      type="button"
                      onClick={() =>
                        void handleQuickPatch(r.id, { is_bookmarked: !r.is_bookmarked })
                      }
                      className={`min-h-[36px] px-2.5 rounded-lg text-xs font-semibold border transition-colors ${
                        r.is_bookmarked
                          ? 'bg-amber-50 dark:bg-amber-950/60 border-amber-300 dark:border-amber-700 text-amber-800 dark:text-amber-300'
                          : 'bg-white dark:bg-stone-900 border-stone-200 dark:border-stone-700 text-stone-600 dark:text-stone-300 hover:border-amber-400'
                      }`}
                    >
                      {r.is_bookmarked ? '★ Saved' : '☆ Save'}
                    </button>

                    <button
                      type="button"
                      onClick={() =>
                        void handleQuickPatch(r.id, { is_completed: !r.is_completed })
                      }
                      className={`min-h-[36px] px-2.5 rounded-lg text-xs font-semibold border transition-colors ${
                        r.is_completed
                          ? 'bg-emerald-50 dark:bg-emerald-950/60 border-emerald-300 dark:border-emerald-700 text-emerald-800 dark:text-emerald-300'
                          : 'bg-white dark:bg-stone-900 border-stone-200 dark:border-stone-700 text-stone-600 dark:text-stone-300 hover:border-emerald-400'
                      }`}
                    >
                      {r.is_completed ? '✓ Studied' : 'Mark Studied'}
                    </button>

                    <button
                      type="button"
                      onClick={() => handleOpenNoteEditor(r)}
                      className="min-h-[36px] px-2.5 rounded-lg text-xs font-semibold bg-stone-100 dark:bg-stone-800 text-stone-700 dark:text-stone-200 hover:bg-stone-200 dark:hover:bg-stone-700"
                    >
                      {r.user_notes ? 'Edit Note' : '+ Note'}
                    </button>
                  </div>

                  {canEditOrDelete && (
                    <div className="flex items-center gap-1.5">
                      <button
                        type="button"
                        onClick={() => openEditModal(r)}
                        className="min-h-[34px] px-2.5 rounded-lg text-xs font-medium text-stone-600 dark:text-stone-300 hover:bg-stone-100 dark:hover:bg-stone-800"
                      >
                        Edit
                      </button>
                      {confirmDeleteId === r.id ? (
                        <button
                          type="button"
                          onClick={() => void handleDelete(r.id)}
                          className="min-h-[34px] px-2.5 rounded-lg text-xs font-semibold bg-rose-600 text-white hover:bg-rose-700"
                        >
                          Confirm Delete
                        </button>
                      ) : (
                        <button
                          type="button"
                          onClick={() => setConfirmDeleteId(r.id)}
                          className="min-h-[34px] px-2.5 rounded-lg text-xs font-medium text-rose-700 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/50"
                        >
                          Delete
                        </button>
                      )}
                    </div>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      )}

      {/* Add / Edit Resource Modal */}
      {modalOpen && (
        <div
          role="dialog"
          aria-modal="true"
          aria-labelledby="resource-modal-title"
          className="fixed inset-0 z-50 flex items-center justify-center bg-stone-950/60 backdrop-blur-xs p-3 sm:p-4 overflow-y-auto"
        >
          <div className="w-full max-w-2xl rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800 shadow-2xl p-5 sm:p-6 my-auto max-h-[92vh] overflow-y-auto space-y-4">
            <div className="flex items-center justify-between gap-2 pb-2 border-b border-stone-100 dark:border-stone-800">
              <div className="inline-flex items-center gap-2">
                <h2
                  id="resource-modal-title"
                  className="text-lg font-bold text-stone-900 dark:text-stone-50"
                >
                  {form.id === null ? 'Add Your Own Study Resource' : 'Edit Study Resource'}
                </h2>
                <InfoTip
                  title="Custom Resources"
                  align="left"
                  text="Save any YouTube link, playlist, Govt PDF, Telegram/Reddit thread, book, or offline note you discover. Your resources are tagged 'My Resource' and preserved across all future database updates."
                />
              </div>
              <button
                type="button"
                onClick={() => setModalOpen(false)}
                aria-label="Close modal"
                className="w-9 h-9 rounded-lg flex items-center justify-center text-stone-500 hover:bg-stone-100 dark:hover:bg-stone-800"
              >
                ✕
              </button>
            </div>

            {formError && (
              <div className="rounded-xl p-3 bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-800 text-xs text-rose-800 dark:text-rose-200">
                {formError}
              </div>
            )}

            <form
              onSubmit={(e) => {
                void handleSubmitModal(e);
              }}
              className="space-y-4"
            >
              {/* URL + Verify & Auto-Fill */}
              <div className="space-y-1.5">
                <div className="flex items-center gap-1.5">
                  <label
                    htmlFor="modal-res-url"
                    className="text-xs font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                  >
                    Resource Link / URL (Optional)
                  </label>
                  <InfoTip
                    title="Verify & Auto-Fill Link"
                    align="left"
                    text="Paste any public YouTube video/playlist/channel, website, PDF, or Reddit URL and tap 'Verify & Auto-Fill' to test reachability and auto-fill the title, creator, and format. Leave blank for physical books or personal notes."
                  />
                </div>
                <div className="flex flex-col sm:flex-row gap-2">
                  <input
                    id="modal-res-url"
                    type="url"
                    value={form.url}
                    onChange={(e) => {
                      setForm((prev) => ({
                        ...prev,
                        url: e.target.value,
                        verifyUrlNow: false,
                      }));
                      setUrlCheckResult(null);
                    }}
                    placeholder="https://www.youtube.com/watch?v=... or https://..."
                    className="flex-1 min-h-[42px] px-3 rounded-xl text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                  />
                  <button
                    type="button"
                    disabled={checkingUrl || !form.url.trim()}
                    onClick={() => void handleVerifyUrlInModal()}
                    className="min-h-[42px] px-3.5 rounded-xl text-xs font-semibold border border-teal-600 text-teal-800 dark:text-teal-300 dark:border-teal-500 hover:bg-teal-50 dark:hover:bg-teal-950/40 disabled:opacity-40 shrink-0"
                  >
                    {checkingUrl ? 'Checking...' : 'Verify & Auto-Fill'}
                  </button>
                </div>

                {urlCheckResult && (
                  <div
                    className={`rounded-xl px-3 py-2 text-xs border ${
                      urlCheckResult.reachable
                        ? 'bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-800 text-emerald-900 dark:text-emerald-200'
                        : 'bg-amber-50 dark:bg-amber-950/40 border-amber-200 dark:border-amber-800 text-amber-900 dark:text-amber-200'
                    }`}
                  >
                    <strong>
                      {urlCheckResult.reachable ? '✓ Link Verified' : '⚠ Could not auto-verify'}
                    </strong>
                    {urlCheckResult.http_status ? ` (HTTP ${urlCheckResult.http_status})` : ''} —{' '}
                    {urlCheckResult.note}
                  </div>
                )}
              </div>

              {/* Syllabus Placement */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div className="space-y-1">
                  <label
                    htmlFor="modal-res-paper"
                    className="text-xs font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                  >
                    Paper *
                  </label>
                  <select
                    id="modal-res-paper"
                    value={form.paperCode}
                    onChange={(e) => {
                      const nextPaper = e.target.value;
                      const pObj = syllabus.find((p) => p.paper_code === nextPaper);
                      setForm((prev) => ({
                        ...prev,
                        paperCode: nextPaper,
                        subjectId: pObj?.children[0]?.id || '',
                        topicId: '',
                      }));
                    }}
                    className="w-full min-h-[42px] px-2.5 rounded-xl text-xs sm:text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100"
                  >
                    {syllabus.map((p) => (
                      <option key={p.id} value={p.paper_code || ''}>
                        {formatPaperCode(p.paper_code || '')}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="space-y-1">
                  <label
                    htmlFor="modal-res-subject"
                    className="text-xs font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                  >
                    Subject
                  </label>
                  <select
                    id="modal-res-subject"
                    value={form.subjectId}
                    onChange={(e) =>
                      setForm((prev) => ({
                        ...prev,
                        subjectId: e.target.value,
                        topicId: '',
                      }))
                    }
                    className="w-full min-h-[42px] px-2.5 rounded-xl text-xs sm:text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100"
                  >
                    <option value="">(Entire Paper)</option>
                    {formSubjects.map((s) => (
                      <option key={s.id} value={s.id}>
                        {s.title}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="space-y-1">
                  <label
                    htmlFor="modal-res-topic"
                    className="text-xs font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                  >
                    Topic (Optional)
                  </label>
                  <select
                    id="modal-res-topic"
                    value={form.topicId}
                    disabled={!form.subjectId}
                    onChange={(e) => setForm((prev) => ({ ...prev, topicId: e.target.value }))}
                    className="w-full min-h-[42px] px-2.5 rounded-xl text-xs sm:text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 disabled:opacity-50"
                  >
                    <option value="">(Entire Subject)</option>
                    {formTopics.map((t) => (
                      <option key={t.id} value={t.id}>
                        {t.title}
                        {t.title_local ? ` (${t.title_local})` : ''}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              {/* Title + Author */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label
                    htmlFor="modal-res-title"
                    className="text-xs font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                  >
                    Resource Title *
                  </label>
                  <input
                    id="modal-res-title"
                    type="text"
                    required
                    minLength={2}
                    maxLength={300}
                    value={form.title}
                    onChange={(e) => setForm((prev) => ({ ...prev, title: e.target.value }))}
                    placeholder="e.g. Odisha Rivers Complete Map Revision"
                    className="w-full min-h-[42px] px-3 rounded-xl text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                  />
                </div>

                <div className="space-y-1">
                  <label
                    htmlFor="modal-res-author"
                    className="text-xs font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                  >
                    Creator / Channel / Publisher
                  </label>
                  <input
                    id="modal-res-author"
                    type="text"
                    maxLength={200}
                    value={form.authorOrSource}
                    onChange={(e) =>
                      setForm((prev) => ({ ...prev, authorOrSource: e.target.value }))
                    }
                    placeholder="e.g. Amit Sengupta, Laxmidhar Sir, NCERT"
                    className="w-full min-h-[42px] px-3 rounded-xl text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                  />
                </div>
              </div>

              {/* Format, Language, Cost, Stage */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="space-y-1">
                  <label
                    htmlFor="modal-res-type"
                    className="text-[11px] font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                  >
                    Format
                  </label>
                  <select
                    id="modal-res-type"
                    value={form.resourceType}
                    onChange={(e) =>
                      setForm((prev) => ({
                        ...prev,
                        resourceType: e.target.value as ResourceType,
                      }))
                    }
                    className="w-full min-h-[40px] px-2 rounded-xl text-xs bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100"
                  >
                    {ALL_RESOURCE_TYPES.map((t) => (
                      <option key={t} value={t}>
                        {RESOURCE_TYPE_META[t].label}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="space-y-1">
                  <label
                    htmlFor="modal-res-lang"
                    className="text-[11px] font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                  >
                    Language
                  </label>
                  <select
                    id="modal-res-lang"
                    value={form.language}
                    onChange={(e) =>
                      setForm((prev) => ({
                        ...prev,
                        language: e.target.value as ResourceLanguage,
                      }))
                    }
                    className="w-full min-h-[40px] px-2 rounded-xl text-xs bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100"
                  >
                    <option value="English">English</option>
                    <option value="Odia">Odia</option>
                    <option value="Hindi">Hindi</option>
                    <option value="Bilingual">Bilingual</option>
                  </select>
                </div>

                <div className="space-y-1">
                  <label
                    htmlFor="modal-res-cost"
                    className="text-[11px] font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                  >
                    Cost
                  </label>
                  <select
                    id="modal-res-cost"
                    value={form.cost}
                    onChange={(e) =>
                      setForm((prev) => ({ ...prev, cost: e.target.value as ResourceCost }))
                    }
                    className="w-full min-h-[40px] px-2 rounded-xl text-xs bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100"
                  >
                    <option value="free">Free</option>
                    <option value="freemium">Freemium</option>
                    <option value="paid">Paid / Book</option>
                  </select>
                </div>

                <div className="space-y-1">
                  <label
                    htmlFor="modal-res-diff"
                    className="text-[11px] font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                  >
                    Stage
                  </label>
                  <select
                    id="modal-res-diff"
                    value={form.difficulty}
                    onChange={(e) =>
                      setForm((prev) => ({
                        ...prev,
                        difficulty: e.target.value as ResourceDifficulty,
                      }))
                    }
                    className="w-full min-h-[40px] px-2 rounded-xl text-xs bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100"
                  >
                    <option value="all">All Stages</option>
                    <option value="beginner">Beginner</option>
                    <option value="exam_level">Exam Level</option>
                    <option value="revision">Quick Revision</option>
                  </select>
                </div>
              </div>

              {/* Description & Personal Notes */}
              <div className="space-y-1">
                <label
                  htmlFor="modal-res-desc"
                  className="text-xs font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                >
                  What It Covers / Why It Helps
                </label>
                <textarea
                  id="modal-res-desc"
                  rows={2}
                  maxLength={2000}
                  value={form.description}
                  onChange={(e) => setForm((prev) => ({ ...prev, description: e.target.value }))}
                  placeholder="Short summary of chapters, tricks, or exam relevance..."
                  className="w-full px-3 py-2 rounded-xl text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                />
              </div>

              <div className="space-y-1">
                <label
                  htmlFor="modal-res-notes"
                  className="text-xs font-semibold uppercase tracking-wider text-stone-600 dark:text-stone-400"
                >
                  My Personal Notes / Timestamps
                </label>
                <textarea
                  id="modal-res-notes"
                  rows={2}
                  maxLength={2000}
                  value={form.userNotes}
                  onChange={(e) => setForm((prev) => ({ ...prev, userNotes: e.target.value }))}
                  placeholder="e.g. Watch from 18:30 for Odisha river tributaries; revise formulas before mock."
                  className="w-full px-3 py-2 rounded-xl text-sm bg-cream-50 dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 focus:outline-none focus:ring-2 focus:ring-teal-600"
                />
              </div>

              {/* Rating, Tags & Bookmark */}
              <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-semibold text-stone-600 dark:text-stone-400">
                    My Rating:
                  </span>
                  <div className="flex items-center gap-0.5">
                    {[1, 2, 3, 4, 5].map((star) => (
                      <button
                        key={star}
                        type="button"
                        aria-label={`Set rating ${star}`}
                        onClick={() =>
                          setForm((prev) => ({
                            ...prev,
                            userRating: prev.userRating === star ? null : star,
                          }))
                        }
                        className={`w-7 h-7 rounded text-sm ${
                          (form.userRating ?? 0) >= star
                            ? 'text-amber-500 bg-amber-50 dark:bg-amber-950/50'
                            : 'text-stone-400 hover:text-amber-500'
                        }`}
                      >
                        ★
                      </button>
                    ))}
                  </div>
                </div>

                <label className="inline-flex items-center gap-2 text-xs font-medium text-stone-700 dark:text-stone-300 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={form.isBookmarked}
                    onChange={(e) =>
                      setForm((prev) => ({ ...prev, isBookmarked: e.target.checked }))
                    }
                    className="w-4 h-4 rounded accent-teal-700"
                  />
                  <span>Pin to Saved (★) immediately</span>
                </label>
              </div>

              {/* Submit Buttons */}
              <div className="flex items-center justify-end gap-2 pt-3 border-t border-stone-100 dark:border-stone-800">
                <button
                  type="button"
                  onClick={() => setModalOpen(false)}
                  className="min-h-[42px] px-4 rounded-xl border border-stone-200 dark:border-stone-700 text-sm font-medium text-stone-700 dark:text-stone-200 hover:bg-stone-100 dark:hover:bg-stone-800"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="min-h-[42px] px-5 rounded-xl bg-teal-700 hover:bg-teal-800 text-white text-sm font-semibold disabled:opacity-50"
                >
                  {submitting
                    ? 'Saving...'
                    : form.id === null
                      ? 'Save Resource'
                      : 'Update Resource'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
