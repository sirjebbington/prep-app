import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import App from '../App';
import { AuthProvider } from '../auth/AuthContext';
import { ExamProvider } from '../context/ExamContext';
import { outboxCount } from '../offline/db';
import { flush } from '../offline/sync';

interface MockServerState {
  role: 'learner' | 'admin' | null;
  planCreated: boolean;
  dayCompletedIds: string[];
  dayMinutes: number;
  dayNotes: string;
  reviewedIds: string[];
  batchReviewsReceived: Array<Record<string, unknown>>;
  pyqConverted: boolean;
  mockSubmissions: number;
  inboxPending: Array<Record<string, unknown>>;
  bulkActions: Array<{ ids: string[]; action: string }>;
  resources: Array<Record<string, unknown>>;
  urlChecksReceived: string[];
  csrfViolations: number;
}

function makeMockExam() {
  return {
    id: 'opsc-aso',
    name: 'OPSC Assistant Section Officer (ASO)',
    code: 'OPSC-ASO',
    is_active: true,
    negative_marking: 0.25,
    total_written_marks: 400,
    config: {
      short_name: 'OPSC ASO',
      exam_date: null,
      papers: [
        {
          code: 'paper_1',
          title: 'General Awareness',
          questions: 100,
          marks: 100,
          duration_min: 90,
          sec_per_question: 54,
          is_written: true,
        },
        {
          code: 'paper_2',
          title: 'Reasoning & Mental Ability + Mathematics',
          questions: 100,
          marks: 100,
          duration_min: 90,
          sec_per_question: 54,
          is_written: true,
        },
        {
          code: 'paper_3',
          title: 'Language (English & Odia)',
          questions: 200,
          marks: 200,
          duration_min: 120,
          sec_per_question: 36,
          is_written: true,
        },
      ],
      sectional_qualifying_pct: { UR: 35, SEBC: 35, SC: 30, ST: 30, PwD: 28 },
      merit: {
        basis: 'Aggregate of Papers I–III (400 marks)',
        tie_breakers: ['Higher marks in Paper I', 'Older in age'],
      },
      booklist: [
        {
          paper_code: 'paper_1',
          items: [{ title: "Lucent's GK", note: 'Core static GK revision' }],
        },
      ],
      skill_test_checklist: [
        {
          area: 'MS Excel',
          items: ['Write SUM and VLOOKUP formulas', 'Toggle absolute reference $A$1 with F4'],
        },
      ],
    },
    prep_guide_markdown: '# OPSC ASO Guide\n\nClear every sectional cutoff.',
  };
}

function makeMockSyllabus() {
  return [
    {
      id: 'opsc-aso:p1',
      parent_id: null,
      level: 'paper',
      title: 'Paper I: General Awareness',
      title_local: null,
      order_index: 0,
      weightage: 10,
      est_hours: 0,
      priority: 'very_high',
      is_skill_test: false,
      paper_code: 'paper_1',
      card_count: 10,
      pyq_count: 5,
      mastery_pct: 40,
      children: [
        {
          id: 'opsc-aso:p1-polity',
          parent_id: 'opsc-aso:p1',
          level: 'subject',
          title: 'Indian Constitution',
          title_local: null,
          order_index: 0,
          weightage: 9,
          est_hours: 0,
          priority: 'high',
          is_skill_test: false,
          paper_code: 'paper_1',
          card_count: 10,
          pyq_count: 5,
          mastery_pct: 40,
          children: [
            {
              id: 'opsc-aso:p1-polity-fr',
              parent_id: 'opsc-aso:p1-polity',
              level: 'topic',
              title: 'Fundamental Rights, DPSP & Fundamental Duties',
              title_local: null,
              order_index: 0,
              weightage: 9,
              est_hours: 7,
              priority: 'very_high',
              is_skill_test: false,
              paper_code: 'paper_1',
              card_count: 10,
              pyq_count: 5,
              mastery_pct: 40,
              children: [],
            },
          ],
        },
      ],
    },
    {
      id: 'opsc-aso:p3',
      parent_id: null,
      level: 'paper',
      title: 'Paper III: Language (English & Odia)',
      title_local: null,
      order_index: 2,
      weightage: 10,
      est_hours: 0,
      priority: 'very_high',
      is_skill_test: false,
      paper_code: 'paper_3',
      card_count: 8,
      pyq_count: 4,
      mastery_pct: 25,
      children: [
        {
          id: 'opsc-aso:p3-odia',
          parent_id: 'opsc-aso:p3',
          level: 'subject',
          title: 'Odia Language',
          title_local: 'ଓଡ଼ିଆ ବ୍ୟାକରଣ',
          order_index: 1,
          weightage: 9,
          est_hours: 0,
          priority: 'high',
          is_skill_test: false,
          paper_code: 'paper_3',
          card_count: 8,
          pyq_count: 4,
          mastery_pct: 25,
          children: [
            {
              id: 'opsc-aso:p3-odia-syn',
              parent_id: 'opsc-aso:p3-odia',
              level: 'topic',
              title: 'Synonyms',
              title_local: 'ପ୍ରତିଶବ୍ଦ',
              order_index: 0,
              weightage: 8,
              est_hours: 5,
              priority: 'high',
              is_skill_test: false,
              paper_code: 'paper_3',
              card_count: 8,
              pyq_count: 4,
              mastery_pct: 25,
              children: [],
            },
          ],
        },
      ],
    },
  ];
}

function makeMockCards() {
  return [
    {
      id: 'card-basic-1',
      card_type: 'basic',
      front: 'Which Article abolishes untouchability in India?',
      back: 'Article 17 of the Indian Constitution.',
      options: null,
      correct_option_index: null,
      explanation: 'Article 17 is an absolute right under Right to Equality.',
      mnemonic_note: '17 = Separate none.',
      is_current_affairs: false,
      event_month: null,
      source_url: null,
      source_ref: null,
      topic_id: 'opsc-aso:p1-polity-fr',
      topic_title: 'Fundamental Rights, DPSP & Fundamental Duties',
      paper_code: 'paper_1',
      tags: ['polity'],
      status: 'published',
      due_at: null,
      lapses: 0,
      is_leech: false,
      is_new: true,
    },
    {
      id: 'card-cloze-2',
      card_type: 'cloze',
      front: 'Hirakud Dam is built across the {{c1::Mahanadi::River}} near Sambalpur.',
      back: 'Mahanadi',
      options: null,
      correct_option_index: null,
      explanation: 'Inaugurated in 1957 across the Mahanadi River.',
      mnemonic_note: null,
      is_current_affairs: false,
      event_month: null,
      source_url: null,
      source_ref: null,
      topic_id: 'opsc-aso:p1-polity-fr',
      topic_title: 'Odisha Physical Geography',
      paper_code: 'paper_1',
      tags: ['odisha'],
      status: 'published',
      due_at: null,
      lapses: 0,
      is_leech: false,
      is_new: true,
    },
    {
      id: 'card-mcq-3',
      card_type: 'mcq',
      front: 'Which is the highest mountain peak in Odisha?',
      back: 'Deomali',
      options: ['Deomali', 'Mahendragiri', 'Malayagiri', 'Meghasani'],
      correct_option_index: 0,
      explanation: 'Deomali in Koraput district rises to ~1,672 metres.',
      mnemonic_note: null,
      is_current_affairs: false,
      event_month: null,
      source_url: null,
      source_ref: null,
      topic_id: 'opsc-aso:p1-polity-fr',
      topic_title: 'Odisha Physical Geography',
      paper_code: 'paper_1',
      tags: ['odisha'],
      status: 'published',
      due_at: null,
      lapses: 0,
      is_leech: false,
      is_new: true,
    },
  ];
}

function installStatefulMockApi(state: MockServerState) {
  const exam = makeMockExam();
  const syllabus = makeMockSyllabus();
  const cards = makeMockCards();
  const todayIso = new Date().toISOString().slice(0, 10);

  const jsonRes = (body: unknown, status = 200) =>
    new Response(JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    });

  return vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const rawUrl = typeof input === 'string' ? input : input instanceof URL ? input.toString() : input.url;
    const url = new URL(rawUrl, 'http://localhost');
    const path = url.pathname;
    const method = (init?.method ?? 'GET').toUpperCase();
    const headers = new Headers(init?.headers);

    if (
      path.startsWith('/api/') &&
      !['GET', 'HEAD', 'OPTIONS'].includes(method) &&
      path !== '/api/auth/login' &&
      headers.get('X-Requested-With') !== 'prep-app'
    ) {
      state.csrfViolations += 1;
      return jsonRes({ detail: 'Missing CSRF header' }, 403);
    }

    const body = init?.body ? JSON.parse(String(init.body)) : null;

    if (path === '/api/auth/me') {
      return state.role ? jsonRes({ role: state.role }) : jsonRes({ detail: 'Auth required' }, 401);
    }
    if (path === '/api/auth/login' && method === 'POST') {
      if (body?.pin === '999999') {
        state.role = 'admin';
        return jsonRes({ role: 'admin' });
      }
      if (body?.pin === '123456') {
        state.role = 'learner';
        return jsonRes({ role: 'learner' });
      }
      return jsonRes({ detail: 'Invalid PIN' }, 401);
    }
    if (path === '/api/auth/logout' && method === 'POST') {
      state.role = null;
      return jsonRes({ ok: true });
    }
    if (path === '/api/exams/active') {
      return jsonRes(exam);
    }
    if (path === '/api/exams') {
      return jsonRes([
        {
          id: exam.id,
          name: exam.name,
          code: exam.code,
          is_active: true,
          negative_marking: 0.25,
          total_written_marks: 400,
        },
      ]);
    }
    if (path === '/api/syllabus') {
      return jsonRes(syllabus);
    }
    if (path === '/api/plans/today') {
      if (!state.planCreated) {
        return jsonRes({ plan: null, day: null, exam_date: null, days_left: null });
      }
      return jsonRes({
        plan: {
          id: 1,
          exam_id: 'opsc-aso',
          start_date: todayIso,
          end_date: '2027-03-15',
          weekday_hours: 3,
          weekend_hours: 6,
          rest_day: null,
          revision_buffer_pct: 22,
          daily_review_pct: 25,
          focus_weights: { paper_1: 1.0, paper_2: 1.0, paper_3: 1.0, paper_4: 0.6 },
          is_active: true,
          created_at: new Date().toISOString(),
        },
        day: {
          id: 101,
          plan_id: 1,
          plan_date: todayIso,
          phase: 'foundation',
          planned_minutes: 180,
          tasks: [
            {
              id: `${todayIso}-0`,
              type: 'srs_review',
              title: 'FSRS Due Flashcards Review',
              minutes: 30,
              link: '/cards?mode=due',
            },
            {
              id: `${todayIso}-1`,
              type: 'topic_study',
              title: 'Study: Fundamental Rights, DPSP & Fundamental Duties',
              minutes: 60,
              topic_id: 'opsc-aso:p1-polity-fr',
              paper_code: 'paper_1',
              link: '/guide#opsc-aso:p1-polity-fr',
            },
          ],
          completed_task_ids: state.dayCompletedIds,
          actual_minutes_logged: state.dayMinutes,
          notes: state.dayNotes,
          status: state.dayCompletedIds.length > 0 ? 'partial' : 'pending',
        },
        exam_date: '2027-03-15',
        days_left: 89,
      });
    }
    if (path === '/api/plans' && method === 'POST') {
      state.planCreated = true;
      return jsonRes({
        plan: {
          id: 1,
          exam_id: 'opsc-aso',
          start_date: body.start_date,
          end_date: body.end_date,
          weekday_hours: body.weekday_hours,
          weekend_hours: body.weekend_hours,
          rest_day: body.rest_day ?? null,
          revision_buffer_pct: 22,
          daily_review_pct: 25,
          focus_weights: body.focus_weights ?? {},
          is_active: true,
          created_at: new Date().toISOString(),
        },
        days_count: 90,
      });
    }
    if (path === '/api/plans/active/days') {
      return jsonRes([]);
    }
    if (path === '/api/plans/days/101' && method === 'PATCH') {
      if (body.completed_task_ids !== undefined) state.dayCompletedIds = body.completed_task_ids;
      if (body.actual_minutes_logged !== undefined) state.dayMinutes = body.actual_minutes_logged;
      if (body.notes !== undefined) state.dayNotes = body.notes;
      return jsonRes({
        id: 101,
        plan_id: 1,
        plan_date: todayIso,
        phase: 'foundation',
        planned_minutes: 180,
        tasks: [],
        completed_task_ids: state.dayCompletedIds,
        actual_minutes_logged: state.dayMinutes,
        notes: state.dayNotes,
        status: 'partial',
      });
    }
    if (path === '/api/cards/queue') {
      return jsonRes({
        cards,
        counts: { due: 1, new_available: 2, new_cap_remaining: 20, leeches: 0 },
      });
    }
    if (path.startsWith('/api/cards/') && path.endsWith('/review') && method === 'POST') {
      const id = path.split('/')[3];
      state.reviewedIds.push(id);
      return jsonRes({
        card_id: id,
        due_at: new Date(Date.now() + 86400000).toISOString(),
        state: 2,
        lapses: 0,
        is_leech: false,
        interval_days: 1.0,
      });
    }
    if (path === '/api/cards/reviews/batch' && method === 'POST') {
      state.batchReviewsReceived.push(...(body?.reviews ?? []));
      return jsonRes({ applied: (body?.reviews ?? []).length, skipped: 0 });
    }
    if (path === '/api/pyqs/meta') {
      return jsonRes({
        years: [2024, 2023],
        papers: [{ paper_code: 'paper_3', count: 200 }],
        total: 400,
      });
    }
    if (path === '/api/pyqs') {
      return jsonRes([
        {
          id: 501,
          exam_id: 'opsc-aso',
          topic_id: 'opsc-aso:p3-odia-syn',
          topic_title: 'Synonyms',
          year: 2024,
          paper_code: 'paper_3',
          subject: 'Odia',
          question_text: "'ସୂର୍ଯ୍ୟ' ଶବ୍ଦର ସଠିକ୍ ପ୍ରତିଶବ୍ଦ ବାଛ।",
          options: ['ରବି', 'ଚନ୍ଦ୍ର', 'ତାରା', 'ମେଘ'],
          correct_option_index: 0,
          explanation: 'ସୂର୍ଯ୍ୟର ପ୍ରତିଶବ୍ଦ: ରବି, ଭାନୁ, ଭାସ୍କର।',
          source_note: 'OPSC ASO Exam-Pattern Practice Question',
          is_bookmarked: false,
          converted_card_id: state.pyqConverted ? 'conv-card-501' : null,
        },
      ]);
    }
    if (path === '/api/pyqs/501/to-card' && method === 'POST') {
      state.pyqConverted = true;
      return jsonRes({ ...cards[2], id: 'conv-card-501' });
    }
    if (path === '/api/mocks/start' && method === 'POST') {
      return jsonRes({
        mode: body.mode,
        paper_code: body.paper_code ?? 'paper_1',
        year: null,
        duration_sec: 5400,
        full_paper: true,
        negative_marking: 0.25,
        questions: [
          {
            ref: 'pyq:501',
            question_text: 'Which Article provides for the Finance Commission?',
            options: ['Article 263', 'Article 280', 'Article 315', 'Article 324'],
            subject: 'Indian Constitution',
            topic_title: 'Constitutional & Statutory Bodies',
          },
        ],
      });
    }
    if (path === '/api/mocks/submit' && method === 'POST') {
      state.mockSubmissions += 1;
      return jsonRes({
        id: 77,
        mode: body.mode,
        paper_code: body.paper_code ?? 'paper_1',
        year: null,
        total_questions: 1,
        attempted: 1,
        correct: 1,
        wrong: 0,
        skipped: 0,
        net_score: 1.0,
        max_marks: 1,
        percentage: 100.0,
        negative_marking: 0.25,
        duration_sec: 45,
        sectional: [
          { category: 'UR', required_pct: 35, required_marks: 0.35, passed: true, pct: 100 },
          { category: 'SC', required_pct: 30, required_marks: 0.3, passed: true, pct: 100 },
        ],
        topic_breakdown: [],
        section_breakdown: [],
        review: [
          {
            ref: 'pyq:501',
            pyq_id: 501,
            question_text: 'Which Article provides for the Finance Commission?',
            options: ['Article 263', 'Article 280', 'Article 315', 'Article 324'],
            selected: 1,
            correct_option_index: 1,
            is_correct: true,
            explanation: 'Article 280 provides for the Finance Commission.',
            subject: 'Indian Constitution',
            topic_id: 'opsc-aso:p1-polity-bodies',
            topic_title: 'Constitutional & Statutory Bodies',
          },
        ],
        created_at: new Date().toISOString(),
      });
    }
    if (path === '/api/mocks') {
      return jsonRes([]);
    }
    if (path === '/api/stats/dashboard') {
      return jsonRes({
        exam_id: 'opsc-aso',
        exam_name: exam.name,
        exam_date: '2027-03-15',
        days_left: 89,
        streak_days: 5,
        today_plan: {
          plan_date: todayIso,
          phase: 'foundation',
          planned_minutes: 180,
          actual_minutes_logged: 45,
          tasks_total: 2,
          tasks_completed: 1,
          status: 'partial',
        },
        cards: {
          due_now: 12,
          new_available: 400,
          total_published: 450,
          leeches: 2,
          reviews_today: 18,
        },
        paper_coverage: [
          {
            paper_code: 'paper_1',
            title: 'General Awareness',
            coverage_pct: 34.5,
            completed_minutes: 120,
            planned_minutes: 348,
          },
        ],
        confidence: {
          negative_marking: 0.25,
          buckets: [
            { confidence: 'sure', attempts: 10, correct: 9, wrong: 1, net: 8.75, net_per_attempt: 0.875, accuracy_pct: 90 },
            { confidence: 'fifty_fifty', attempts: 6, correct: 4, wrong: 2, net: 3.5, net_per_attempt: 0.583, accuracy_pct: 66.7 },
          ],
          fifty_fifty_verdict: 'positive',
        },
        recent_mocks: [],
        reviews_14d: [{ date: todayIso, count: 18 }],
        top_leeches: [],
      });
    }
    if (path === '/api/admin/inbox') {
      return jsonRes(state.inboxPending);
    }
    if (path === '/api/admin/cards/bulk' && method === 'POST') {
      state.bulkActions.push({ ids: body.ids, action: body.action });
      state.inboxPending = state.inboxPending.filter((c) => !body.ids.includes(c.id));
      return jsonRes({ updated: body.ids.length });
    }
    if (path === '/api/admin/inventory') {
      return jsonRes({
        exam_id: 'opsc-aso',
        exam_name: exam.name,
        cards: { published: 450, pending_review: 1, archived: 0, total: 451 },
        pyqs: 400,
        mocks: 1,
        enabled_sources: 16,
        topics: 92,
      });
    }
    if (path === '/api/admin/sources') {
      return jsonRes([]);
    }
    if (path === '/api/resources' && method === 'GET') {
      const items = state.resources;
      return jsonRes({
        items,
        counts: {
          total: items.length,
          curated_verified: items.filter((r) => r.is_curated && r.is_verified).length,
          user_added: items.filter((r) => !r.is_curated).length,
          bookmarked: items.filter((r) => r.is_bookmarked).length,
          completed: items.filter((r) => r.is_completed).length,
          by_paper: { paper_1: 1, paper_3: 1 },
          by_type: {},
        },
      });
    }
    if (path === '/api/resources/check-url' && method === 'POST') {
      state.urlChecksReceived.push(String(body.url));
      return jsonRes({
        url: body.url,
        reachable: true,
        http_status: 200,
        detected_type: 'youtube_video',
        suggested_title: 'Odisha Geography Rivers Quick Revision',
        suggested_author: 'OPSC StudyIQ',
        verified_meta: {
          checked_at: todayIso,
          method: 'youtube_oembed',
          http_status: 200,
          resolved_title: 'Odisha Geography Rivers Quick Revision',
          resolved_author: 'OPSC StudyIQ',
        },
        note: 'Verified live public YouTube resource via YouTube oEmbed.',
      });
    }
    if (path === '/api/resources' && method === 'POST') {
      const nextId = 500 + state.resources.length + 1;
      const created = {
        id: nextId,
        exam_id: 'opsc-aso',
        node_id: body.node_id,
        node_level: 'topic',
        node_title: 'Fundamental Rights, DPSP & Fundamental Duties',
        node_title_local: null,
        subject_id: 'opsc-aso:p1-polity',
        subject_title: 'Indian Constitution',
        paper_code: 'paper_1',
        title: body.title,
        resource_type: body.resource_type,
        url: body.url ?? null,
        author_or_source: body.author_or_source ?? '',
        description: body.description ?? '',
        community_note: null,
        language: body.language ?? 'English',
        cost: body.cost ?? 'free',
        difficulty: body.difficulty ?? 'all',
        tags: body.tags ?? [],
        is_curated: false,
        is_verified: Boolean(body.verify_url_now),
        verified_meta: body.verify_url_now
          ? { checked_at: todayIso, method: 'youtube_oembed', http_status: 200 }
          : null,
        is_bookmarked: Boolean(body.is_bookmarked),
        is_completed: false,
        user_notes: body.user_notes ?? '',
        user_rating: body.user_rating ?? null,
        is_direct_match: true,
        order_index: 500,
        created_at: new Date().toISOString(),
      };
      state.resources.unshift(created);
      return jsonRes(created, 201);
    }
    if (/^\/api\/resources\/\d+$/.test(path) && method === 'PATCH') {
      const id = Number(path.split('/').pop());
      const target = state.resources.find((r) => r.id === id);
      if (!target) return jsonRes({ detail: 'Not found' }, 404);
      Object.assign(target, body);
      return jsonRes(target);
    }
    if (/^\/api\/resources\/\d+$/.test(path) && method === 'DELETE') {
      const id = Number(path.split('/').pop());
      state.resources = state.resources.filter((r) => r.id !== id);
      return jsonRes({ deleted: true, id });
    }

    return jsonRes({ detail: `Unhandled mock path ${method} ${path}` }, 404);
  });
}

function renderApp(initialRoute: string) {
  return render(
    <MemoryRouter initialEntries={[initialRoute]}>
      <AuthProvider>
        <ExamProvider>
          <App />
        </ExamProvider>
      </AuthProvider>
    </MemoryRouter>
  );
}

describe('OPSC ASO Exam Prep PWA — Frontend End-to-End Tests', () => {
  let state: MockServerState;
  let fetchSpy: ReturnType<typeof installStatefulMockApi>;

  beforeEach(() => {
    localStorage.clear();
    Object.defineProperty(navigator, 'onLine', { configurable: true, value: true });
    state = {
      role: null,
      planCreated: false,
      dayCompletedIds: [],
      dayMinutes: 0,
      dayNotes: '',
      reviewedIds: [],
      batchReviewsReceived: [],
      pyqConverted: false,
      mockSubmissions: 0,
      inboxPending: [
        {
          ...makeMockCards()[0],
          id: 'pending-card-1',
          front: 'Pending staged news card for admin approval',
          status: 'pending_review',
        },
      ],
      bulkActions: [],
      resources: [
        {
          id: 101,
          exam_id: 'opsc-aso',
          node_id: 'opsc-aso:p1-polity',
          node_level: 'subject',
          node_title: 'Indian Constitution',
          node_title_local: null,
          subject_id: 'opsc-aso:p1-polity',
          subject_title: 'Indian Constitution',
          paper_code: 'paper_1',
          title: 'Indian Polity Complete Playlist — Bookstawa',
          resource_type: 'youtube_playlist',
          url: 'https://www.youtube.com/playlist?list=PLZfz5K8XpMW2mGIuerMSMDc5LjeoAABjN',
          author_or_source: 'Bookstawa',
          description: 'Visual animated playlist covering Preamble, FR, DPSP, Parliament & Judiciary.',
          community_note: 'Top Reddit pick alongside M. Laxmikanth.',
          language: 'Bilingual',
          cost: 'free',
          difficulty: 'all',
          tags: ['polity'],
          is_curated: true,
          is_verified: true,
          verified_meta: {
            checked_at: '2026-12-16',
            method: 'youtube_oembed',
            http_status: 200,
            resolved_title: 'Indian Polity for UPSC | Bookstawa',
            resolved_author: 'Bookstawa',
          },
          is_bookmarked: false,
          is_completed: false,
          user_notes: '',
          user_rating: null,
          is_direct_match: true,
          order_index: 1,
          created_at: new Date().toISOString(),
        },
        {
          id: 102,
          exam_id: 'opsc-aso',
          node_id: 'opsc-aso:p3-odia',
          node_level: 'subject',
          node_title: 'Odia Language',
          node_title_local: 'ଓଡ଼ିଆ ବ୍ୟାକରଣ',
          subject_id: 'opsc-aso:p3-odia',
          subject_title: 'Odia Language',
          paper_code: 'paper_3',
          title: 'ଓଡ଼ିଆ ବ୍ୟାକରଣ Master Video — Laxmidhar Sir',
          resource_type: 'youtube_video',
          url: 'https://www.youtube.com/watch?v=K7Zg33J0xfM',
          author_or_source: 'Laxmidhar Sir',
          description: 'Single-video Odia Grammar revision with 500+ questions.',
          community_note: 'Consensus Odisha exam marathon.',
          language: 'Odia',
          cost: 'free',
          difficulty: 'all',
          tags: ['odia'],
          is_curated: true,
          is_verified: true,
          verified_meta: {
            checked_at: '2026-12-16',
            method: 'youtube_oembed',
            http_status: 200,
            resolved_title: 'Odia Grammar Master Video',
            resolved_author: 'Laxmidhar Sir',
          },
          is_bookmarked: false,
          is_completed: false,
          user_notes: '',
          user_rating: null,
          is_direct_match: true,
          order_index: 2,
          created_at: new Date().toISOString(),
        },
      ],
      urlChecksReceived: [],
      csrfViolations: 0,
    };
    fetchSpy = installStatefulMockApi(state);
  });

  afterEach(() => {
    fetchSpy.mockRestore();
  });

  it('logs in via PinPad, creates a study plan, checks tasks, and opens/closes InfoTip popovers', async () => {
    const user = userEvent.setup();
    renderApp('/login');

    // Enter 123456 on the numeric PinPad
    for (const digit of ['1', '2', '3', '4', '5', '6']) {
      await user.click(screen.getByRole('button', { name: digit }));
    }
    await user.click(screen.getByRole('button', { name: /unlock|enter|sign in|submit/i }));

    // Redirects to TodayPage plan builder
    expect(await screen.findByText(/Build Your Study Plan/i)).toBeInTheDocument();

    // Test InfoTip ("i") popover on Target / Exam Date
    const targetInfoBtn = screen.getByRole('button', { name: /Info: Target \/ Exam Date/i });
    await user.click(targetInfoBtn);
    expect(screen.getByRole('tooltip')).toHaveTextContent(/caps FSRS flashcard intervals/i);
    await user.keyboard('{Escape}');
    expect(screen.queryByRole('tooltip')).not.toBeInTheDocument();

    // Create plan
    await user.click(screen.getByRole('button', { name: /Generate Study Plan/i }));
    expect(await screen.findByText(/Today's Focus/i)).toBeInTheDocument();

    // Check first task and verify Rebalance InfoTip works too
    const checkbox = screen.getAllByRole('checkbox')[0];
    await user.click(checkbox);
    await waitFor(() => expect(state.dayCompletedIds.length).toBe(1));

    await user.click(screen.getByRole('button', { name: /Info: One-Click Rebalance/i }));
    expect(screen.getByRole('tooltip')).toHaveTextContent(/without modifying or deleting past completed logs/i);
    expect(state.csrfViolations).toBe(0);
  });

  it('navigates Cards with Previous / Next buttons, reveals Cloze, uses MCQ Confidence Mode, and queues/flushes offline reviews in IndexedDB', async () => {
    const user = userEvent.setup();
    state.role = 'learner';
    renderApp('/cards?mode=all');

    // Card 1 (Basic)
    expect(await screen.findByText(/Which Article abolishes untouchability/i)).toBeInTheDocument();
    const prevBtn = screen.getByRole('button', { name: /Previous/i });
    const nextBtn = screen.getByRole('button', { name: /Next/i });
    expect(prevBtn).toBeDisabled();
    expect(nextBtn).toBeEnabled();

    // Navigate forward to Card 2 (Cloze) using Next ->
    await user.click(nextBtn);
    expect(await screen.findByText(/Hirakud Dam is built across the/i)).toBeInTheDocument();
    expect(screen.getByText('[River]')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Previous/i })).toBeEnabled();

    // Navigate back to Card 1 using <- Previous
    await user.click(screen.getByRole('button', { name: /Previous/i }));
    expect(await screen.findByText(/Which Article abolishes untouchability/i)).toBeInTheDocument();

    // Jump forward twice to Card 3 (MCQ)
    await user.click(screen.getByRole('button', { name: /Next/i }));
    await user.click(screen.getByRole('button', { name: /Next/i }));
    expect(await screen.findByText(/highest mountain peak in Odisha/i)).toBeInTheDocument();

    // Select 50-50 confidence and correct option (Deomali)
    await user.click(screen.getByRole('button', { name: /50-50/i }));
    await user.click(screen.getByRole('button', { name: /Deomali/i }));
    await user.click(screen.getByRole('button', { name: /Check Answer/i }));
    expect(await screen.findByText(/Suggested: 2 Hard/i)).toBeInTheDocument();

    // Go OFFLINE -> rate card -> verify queued in IndexedDB -> come ONLINE -> flush batch!
    Object.defineProperty(navigator, 'onLine', { configurable: true, value: false });
    fireEvent(window, new Event('offline'));

    await user.click(screen.getByRole('button', { name: /2\s*Hard/i }));
    await waitFor(async () => {
      expect(await outboxCount()).toBe(1);
    });

    Object.defineProperty(navigator, 'onLine', { configurable: true, value: true });
    await flush();
    await waitFor(async () => {
      expect(await outboxCount()).toBe(0);
    });
    expect(state.batchReviewsReceived).toHaveLength(1);
    expect(state.batchReviewsReceived[0].card_id).toBe('card-mcq-3');
    expect(state.batchReviewsReceived[0].confidence).toBe('fifty_fifty');
    expect(state.csrfViolations).toBe(0);
  });

  it('practices Odia PYQs, converts to Flashcard, and completes a Timed Mock with Sectional Cutoffs', async () => {
    const user = userEvent.setup();
    state.role = 'learner';
    renderApp('/pyqs');

    expect(await screen.findByText(/'ସୂର୍ଯ୍ୟ' ଶବ୍ଦର ସଠିକ୍ ପ୍ରତିଶବ୍ଦ ବାଛ।/)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /Reveal Answer/i }));
    await user.click(screen.getByRole('button', { name: /^Send to Flashcards$/i }));
    expect(await screen.findByRole('button', { name: /In Flashcards ✓/i })).toBeInTheDocument();

    // Switch to Mock tab -> Start Timed Mock -> answer & submit
    await user.click(screen.getByRole('button', { name: /^Mock$/i }));
    await user.click(screen.getByRole('button', { name: /Start Timed Mock/i }));
    expect(await screen.findByText(/Which Article provides for the Finance Commission/i)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /Article 280/i }));
    await user.click(screen.getByRole('button', { name: /Mark for Review/i }));
    await user.click(screen.getByRole('button', { name: /Submit Mock/i }));

    const dialog = await screen.findByRole('dialog');
    await user.click(within(dialog).getByRole('button', { name: /Confirm Submit/i }));

    expect(await screen.findByText(/Sectional Qualifying/i)).toBeInTheDocument();
    expect(state.mockSubmissions).toBe(1);
  });

  it('renders Guide calculator + Paper IV checklist, Stats dashboard, and Admin Inbox approval', async () => {
    const user = userEvent.setup();
    state.role = 'admin';
    renderApp('/guide');

    expect(await screen.findByText(/Interactive Negative-Marking Calculator/i)).toBeInTheDocument();
    expect(screen.getAllByText('+0.375').length).toBeGreaterThanOrEqual(1);
    const skillCheckbox = screen.getByLabelText(/Write SUM and VLOOKUP formulas/i);
    await user.click(skillCheckbox);
    expect(localStorage.getItem('prep_skill_checklist')).toContain('MS Excel::0');

    // Navigate to Stats via sidebar/bottom nav link
    await user.click(screen.getAllByRole('link', { name: /^Stats$/i })[0]);
    expect(await screen.findByText(/50-50 Verdict: \+EV/i)).toBeInTheDocument();

    // Navigate to Admin and approve pending card
    await user.click(screen.getByRole('link', { name: /^Admin$/i }));
    expect(await screen.findByText(/Pending staged news card for admin approval/i)).toBeInTheDocument();
    await user.click(screen.getByLabelText(/Select all/i));
    await user.click(screen.getByRole('button', { name: /^Approve$/i }));

    await waitFor(() => {
      expect(state.bulkActions).toHaveLength(1);
      expect(state.bulkActions[0]).toEqual({ ids: ['pending-card-1'], action: 'approve' });
    });
    expect(state.csrfViolations).toBe(0);
  });

  it('browses Verified Resource Hub, inspects Verification InfoTip, auto-fills via Check URL, saves, annotates, and deletes a custom resource', async () => {
    const user = userEvent.setup();
    state.role = 'learner';
    renderApp('/resources?node=opsc-aso:p1-polity-fr');

    // Curated parent-subject resource appears via subject-wide inheritance
    expect(await screen.findByText(/Verified Resource Hub/i)).toBeInTheDocument();
    expect(await screen.findByText(/Indian Polity Complete Playlist — Bookstawa/i)).toBeInTheDocument();
    expect(screen.getByText(/^Subject-Wide Core$/)).toBeInTheDocument();

    // Open Verification Evidence InfoTip ("i")
    const verifyInfoBtn = screen.getAllByRole('button', { name: /Info: Verification Evidence/i })[0];
    await user.click(verifyInfoBtn);
    expect(screen.getByRole('tooltip')).toHaveTextContent(/YouTube oEmbed API \(HTTP 200\)/i);
    await user.keyboard('{Escape}');

    // Open "+ Add My Resource" modal, paste YouTube URL, run Verify & Auto-Fill
    await user.click(screen.getByRole('button', { name: /\+ Add My Resource/i }));
    const dialog = await screen.findByRole('dialog');
    const urlInput = within(dialog).getByLabelText(/Resource Link \/ URL/i);
    await user.type(urlInput, 'https://www.youtube.com/watch?v=ekGc1SYdXHg');
    await user.click(within(dialog).getByRole('button', { name: /^Verify & Auto-Fill$/i }));

    expect(await within(dialog).findByText(/Link Verified/i)).toBeInTheDocument();
    expect(within(dialog).getByLabelText(/Resource Title/i)).toHaveValue(
      'Odisha Geography Rivers Quick Revision'
    );
    expect(state.urlChecksReceived).toContain('https://www.youtube.com/watch?v=ekGc1SYdXHg');

    // Add personal note, bookmark immediately, and submit
    await user.type(
      within(dialog).getByLabelText(/My Personal Notes/i),
      'Watch from 12:00 for Mahanadi tributaries'
    );
    await user.click(within(dialog).getByLabelText(/Pin to Saved/i));
    await user.click(within(dialog).getByRole('button', { name: /^Save Resource$/i }));

    // Custom resource renders with "My Resource" badge and saved note
    expect(
      await screen.findByRole('heading', { name: /Odisha Geography Rivers Quick Revision/i })
    ).toBeInTheDocument();
    expect(screen.getByText(/^My Resource$/)).toBeInTheDocument();
    expect(screen.getByText(/Watch from 12:00 for Mahanadi tributaries/i)).toBeInTheDocument();

    // Delete the custom resource
    await user.click(screen.getByRole('button', { name: /^Delete$/i }));
    await user.click(screen.getByRole('button', { name: /^Confirm Delete$/i }));
    await waitFor(() => {
      expect(
        screen.queryByRole('heading', { name: /Odisha Geography Rivers Quick Revision/i })
      ).not.toBeInTheDocument();
    });
    expect(screen.getByText(/Resource deleted/i)).toBeInTheDocument();
    expect(state.csrfViolations).toBe(0);
  });
});
