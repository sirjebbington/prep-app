export type Role = 'learner' | 'admin';

export interface RoleOut {
  role: Role;
}

export type CategoryCode = 'UR' | 'SEBC' | 'SC' | 'ST' | 'PwD';

// --- Exams & Syllabus ---
export interface ExamSummaryOut {
  id: string;
  name: string;
  code: string;
  is_active: boolean;
  negative_marking: number;
  total_written_marks: number;
}

export interface ExamPaperSection {
  name: string;
  questions: number;
  marks: number;
}

export interface ExamPaperConfig {
  code: string;
  title: string;
  questions: number;
  marks: number;
  duration_min: number;
  sec_per_question?: number;
  is_written?: boolean;
  qualifying_only?: boolean;
  qualifying_pct?: number;
  qualifying_marks?: number;
  sections?: ExamPaperSection[];
  tasks?: string[];
}

export interface ExamBooklistGroup {
  paper_code: string;
  items: Array<{
    title: string;
    note: string;
  }>;
}

export interface SkillTestChecklistGroup {
  area: string;
  items: string[];
}

export interface ExamConfig {
  short_name?: string;
  exam_date?: string | null;
  papers?: ExamPaperConfig[];
  sectional_qualifying_pct?: Record<string, number>;
  merit?: {
    basis: string;
    tie_breakers: string[];
  };
  srs?: {
    ca_ratio?: number;
    new_cards_per_day?: number;
    desired_retention?: number;
  };
  planner_defaults?: {
    revision_buffer_pct?: number;
    daily_review_pct?: number;
    min_written_paper_share?: number;
    focus_weights?: Record<string, number>;
  };
  booklist?: ExamBooklistGroup[];
  skill_test_checklist?: SkillTestChecklistGroup[];
  [key: string]: unknown;
}

export interface ExamDetailOut extends ExamSummaryOut {
  config: ExamConfig;
  prep_guide_markdown: string;
}

export interface SyllabusTreeNodeOut {
  id: string;
  parent_id: string | null;
  level: string;
  title: string;
  title_local: string | null;
  order_index: number;
  weightage: number;
  est_hours: number;
  priority: string;
  is_skill_test: boolean;
  paper_code: string | null;
  card_count: number;
  pyq_count: number;
  resource_count?: number;
  mastery_pct: number;
  children: SyllabusTreeNodeOut[];
}

// --- Cards & SRS ---
export type CardType = 'basic' | 'cloze' | 'mcq';
export type CardStatus = 'pending_review' | 'published' | 'archived';
export type ConfidenceLevel = 'sure' | 'fifty_fifty' | 'guess' | 'skip';
export type RatingValue = 1 | 2 | 3 | 4;

export interface CardOut {
  id: string;
  card_type: CardType | string;
  front: string;
  back: string;
  options: string[] | null;
  correct_option_index: number | null;
  explanation: string;
  mnemonic_note: string | null;
  is_current_affairs: boolean;
  event_month: string | null;
  source_url: string | null;
  source_ref: string | null;
  topic_id: string;
  topic_title: string;
  paper_code: string | null;
  tags: string[];
  status: CardStatus | string;
  due_at: string | null;
  lapses: number;
  is_leech: boolean;
  is_new: boolean;
}

export interface QueueCountsOut {
  due: number;
  new_available: number;
  new_cap_remaining: number;
  leeches: number;
}

export interface CardQueueOut {
  cards: CardOut[];
  counts: QueueCountsOut;
}

export interface ReviewIn {
  rating: RatingValue;
  confidence?: ConfidenceLevel | null;
  is_correct?: boolean | null;
  time_taken_ms?: number | null;
  reviewed_at?: string | null;
  client_review_id?: string | null;
}

export interface BatchReviewItemIn extends ReviewIn {
  card_id: string;
}

export interface ReviewOut {
  card_id: string;
  due_at: string;
  state: number;
  lapses: number;
  is_leech: boolean;
  interval_days: number;
}

export interface BatchReviewOut {
  applied: number;
  skipped: number;
}

export interface CardBookmarkOut {
  card_id: string;
  bookmarked: boolean;
  tags: string[];
}

// --- PYQs ---
export interface PyqOut {
  id: number;
  exam_id: string;
  topic_id: string | null;
  topic_title: string;
  year: number;
  paper_code: string;
  subject: string;
  question_text: string;
  options: string[];
  correct_option_index: number;
  explanation: string;
  source_note: string | null;
  is_bookmarked: boolean;
  converted_card_id: string | null;
}

export interface PyqMetaOut {
  years: number[];
  papers: Array<{
    paper_code: string;
    count: number;
  }>;
  total: number;
}

export interface PyqBookmarkOut {
  id: number;
  is_bookmarked: boolean;
}

// --- Mocks ---
export type MockMode = 'pyq_paper' | 'topic_drill' | 'ca_drill';

export interface MockStartIn {
  mode: MockMode;
  paper_code?: string | null;
  year?: number | null;
  topic_id?: string | null;
  count: number;
}

export interface MockQuestionOut {
  ref: string;
  question_text: string;
  options: string[];
  subject: string;
  topic_title: string;
}

export interface MockStartOut {
  mode: MockMode | string;
  paper_code: string | null;
  year: number | null;
  duration_sec: number;
  full_paper: boolean;
  negative_marking: number;
  questions: MockQuestionOut[];
}

export interface MockAnswerIn {
  selected: number | null;
  marked: boolean;
}

export interface MockSubmitIn {
  mode: MockMode;
  paper_code?: string | null;
  year?: number | null;
  refs: string[];
  answers: Record<string, MockAnswerIn>;
  duration_sec: number;
}

export interface SectionalResultOut {
  category: string;
  required_pct: number;
  required_marks: number;
  passed: boolean;
  pct: number;
}

export interface TopicBreakdownOut {
  topic_id: string;
  topic_title: string;
  total: number;
  attempted: number;
  correct: number;
  wrong: number;
  skipped: number;
  net_score: number;
  accuracy_pct: number;
}

export interface SectionBreakdownOut {
  section: string;
  total: number;
  attempted: number;
  correct: number;
  wrong: number;
  skipped: number;
  net_score: number;
  accuracy_pct: number;
}

export interface MockReviewItemOut {
  ref: string;
  pyq_id: number | null;
  question_text: string;
  options: string[];
  selected: number | null;
  correct_option_index: number;
  is_correct: boolean | null;
  explanation: string;
  subject: string;
  topic_id: string | null;
  topic_title: string;
}

export interface MockListItemOut {
  id: number;
  mode: string;
  paper_code: string | null;
  year: number | null;
  total_questions: number;
  attempted: number;
  correct: number;
  wrong: number;
  skipped: number;
  net_score: number;
  max_marks: number;
  percentage: number;
  duration_sec: number;
  created_at: string;
}

export interface MockResultOut extends MockListItemOut {
  negative_marking: number;
  sectional: SectionalResultOut[];
  topic_breakdown: TopicBreakdownOut[];
  section_breakdown: SectionBreakdownOut[];
  review: MockReviewItemOut[];
}

// --- Study Plans ---
export interface PlanTask {
  id: string;
  type: string;
  title: string;
  minutes: number;
  topic_id?: string | null;
  paper_code?: string | null;
  link?: string;
}

export interface PlanDayOut {
  id: number;
  plan_id: number;
  plan_date: string;
  phase: string;
  planned_minutes: number;
  tasks: PlanTask[];
  completed_task_ids: string[];
  actual_minutes_logged: number;
  notes: string;
  status: string;
}

export interface PlanOut {
  id: number;
  exam_id: string;
  start_date: string;
  end_date: string;
  weekday_hours: number;
  weekend_hours: number;
  rest_day: number | null;
  revision_buffer_pct: number;
  daily_review_pct: number;
  focus_weights: Record<string, number>;
  is_active: boolean;
  created_at: string;
}

export interface TodayPlanOut {
  plan: PlanOut | null;
  day: PlanDayOut | null;
  exam_date: string | null;
  days_left: number | null;
}

export interface PlanCreateIn {
  start_date: string;
  end_date: string;
  weekday_hours: number;
  weekend_hours: number;
  rest_day?: number | null;
  revision_buffer_pct?: number | null;
  daily_review_pct?: number | null;
  focus_weights?: Record<string, number> | null;
}

export interface PlanCreateOut {
  plan: PlanOut;
  days_count: number;
}

export interface PlanDayPatchIn {
  completed_task_ids?: string[];
  actual_minutes_logged?: number;
  notes?: string;
}

export interface PlanRebalanceOut {
  preserved_days: number;
  rebuilt_days: number;
  compressed: boolean;
  remaining_topic_minutes: number;
}

// --- Stats ---
export interface ConfidenceBucketOut {
  confidence: ConfidenceLevel;
  attempts: number;
  correct: number;
  wrong: number;
  net: number;
  net_per_attempt: number;
  accuracy_pct: number;
}

export interface ConfidenceStatsOut {
  negative_marking: number;
  buckets: ConfidenceBucketOut[];
  fifty_fifty_verdict: 'insufficient' | 'positive' | 'negative';
}

export interface PaperCoverageOut {
  paper_code: string;
  title: string;
  coverage_pct: number;
  completed_minutes: number;
  planned_minutes: number;
}

export interface TodayPlanSummaryOut {
  plan_date: string;
  phase: string;
  planned_minutes: number;
  actual_minutes_logged: number;
  tasks_total: number;
  tasks_completed: number;
  status: string;
}

export interface DashboardStatsOut {
  exam_id: string;
  exam_name: string;
  exam_date: string | null;
  days_left: number | null;
  streak_days: number;
  today_plan: TodayPlanSummaryOut | null;
  cards: {
    due_now: number;
    new_available: number;
    total_published: number;
    leeches: number;
    reviews_today: number;
  };
  paper_coverage: PaperCoverageOut[];
  confidence: ConfidenceStatsOut;
  recent_mocks: Array<{
    id: number;
    mode: string;
    paper_code: string | null;
    year: number | null;
    total_questions: number;
    correct: number;
    wrong: number;
    skipped: number;
    net_score: number;
    created_at: string;
  }>;
  reviews_14d: Array<{
    date: string;
    count: number;
  }>;
  top_leeches: Array<{
    id: string;
    front: string;
    lapses: number;
    topic_id: string;
    topic_title: string;
  }>;
}

// --- Admin ---
export interface AdminInventoryOut {
  exam_id: string;
  exam_name: string;
  cards: {
    published: number;
    pending_review: number;
    archived: number;
    total: number;
  };
  pyqs: number;
  mocks: number;
  enabled_sources: number;
  topics: number;
}

export interface BulkCardsActionIn {
  ids: string[];
  action: 'approve' | 'reject' | 'archive';
}

export interface AdminCardPatchIn {
  topic_id?: string;
  card_type?: CardType;
  front?: string;
  back?: string;
  options?: string[];
  correct_option_index?: number;
  explanation?: string;
  mnemonic_note?: string;
  is_current_affairs?: boolean;
  event_month?: string;
  source_url?: string;
  tags?: string[];
  status?: CardStatus;
}

export interface AdminPyqImportIn {
  format: 'json' | 'csv';
  content: string;
  dry_run: boolean;
}

export interface PyqImportResultOut {
  inserted: number;
  duplicates: number;
  invalid: number;
  errors: Array<{
    index: number;
    error: string;
  }>;
  dry_run: boolean;
}

export type SourceType = 'rss' | 'webpage' | 'search_query';

export interface SourceProfileOut {
  id: number;
  exam_id: string;
  name: string;
  source_type: SourceType | string;
  url_or_query: string;
  default_topic_id: string | null;
  is_current_affairs: boolean;
  enabled: boolean;
}

export interface SourceProfileIn {
  name: string;
  source_type: SourceType;
  url_or_query: string;
  default_topic_id?: string | null;
  is_current_affairs: boolean;
  enabled: boolean;
}

export interface SourceProfilePatchIn {
  name?: string;
  source_type?: SourceType;
  url_or_query?: string;
  default_topic_id?: string | null;
  is_current_affairs?: boolean;
  enabled?: boolean;
}

// --- Study Resources ---
export type ResourceType =
  | 'youtube_video'
  | 'youtube_playlist'
  | 'youtube_channel'
  | 'official_portal'
  | 'practice_portal'
  | 'book'
  | 'community_thread'
  | 'article_pdf'
  | 'personal_note';

export type ResourceLanguage = 'English' | 'Odia' | 'Hindi' | 'Bilingual';
export type ResourceCost = 'free' | 'freemium' | 'paid';
export type ResourceDifficulty = 'beginner' | 'exam_level' | 'revision' | 'all';

export interface ResourceVerifiedMeta {
  checked_at?: string;
  method?: string;
  http_status?: number | null;
  resolved_title?: string;
  resolved_author?: string;
}

export interface ResourceOut {
  id: number;
  exam_id: string;
  node_id: string;
  node_level: string;
  node_title: string;
  node_title_local: string | null;
  subject_id: string | null;
  subject_title: string;
  paper_code: string | null;
  title: string;
  resource_type: ResourceType | string;
  url: string | null;
  author_or_source: string;
  description: string;
  community_note: string | null;
  language: ResourceLanguage | string;
  cost: ResourceCost | string;
  difficulty: ResourceDifficulty | string;
  tags: string[];
  is_curated: boolean;
  is_verified: boolean;
  verified_meta: ResourceVerifiedMeta | null;
  is_bookmarked: boolean;
  is_completed: boolean;
  user_notes: string;
  user_rating: number | null;
  is_direct_match: boolean;
  order_index: number;
  created_at: string;
}

export interface ResourceCountsOut {
  total: number;
  curated_verified: number;
  user_added: number;
  bookmarked: number;
  completed: number;
  by_paper: Record<string, number>;
  by_type: Record<string, number>;
}

export interface ResourceListOut {
  items: ResourceOut[];
  counts: ResourceCountsOut;
}

export interface ResourceCreateIn {
  node_id: string;
  title: string;
  resource_type: ResourceType;
  url?: string | null;
  author_or_source?: string;
  description?: string;
  language?: ResourceLanguage;
  cost?: ResourceCost;
  difficulty?: ResourceDifficulty;
  tags?: string[];
  user_notes?: string;
  user_rating?: number | null;
  is_bookmarked?: boolean;
  verify_url_now?: boolean;
}

export interface ResourcePatchIn {
  node_id?: string;
  title?: string;
  resource_type?: ResourceType;
  url?: string | null;
  author_or_source?: string;
  description?: string;
  community_note?: string | null;
  language?: ResourceLanguage;
  cost?: ResourceCost;
  difficulty?: ResourceDifficulty;
  tags?: string[];
  is_bookmarked?: boolean;
  is_completed?: boolean;
  user_notes?: string;
  user_rating?: number | null;
}

export interface UrlCheckOut {
  url: string;
  reachable: boolean;
  http_status: number | null;
  detected_type: ResourceType | string;
  suggested_title: string | null;
  suggested_author: string | null;
  verified_meta: ResourceVerifiedMeta | null;
  note: string;
}
