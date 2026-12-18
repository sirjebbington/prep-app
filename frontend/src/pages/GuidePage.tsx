import { useEffect, useMemo, useRef, useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { api } from '../api/client';
import type { CategoryCode, SyllabusTreeNodeOut } from '../api/types';
import { InfoTip } from '../components/InfoTip';
import { useActiveExam } from '../context/ExamContext';
import { formatPaperCode } from '../lib/format';
import { getCategory, getSkillChecklist, setSkillChecklist } from '../lib/prefs';

function priorityBadgeClass(priority: string): string {
  switch (priority) {
    case 'very_high':
      return 'bg-rose-50 text-rose-700 border-rose-200 dark:bg-rose-950/60 dark:text-rose-300 dark:border-rose-800';
    case 'high':
      return 'bg-amber-50 text-amber-800 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800';
    default:
      return 'bg-stone-100 text-stone-600 border-stone-200 dark:bg-stone-800 dark:text-stone-300 dark:border-stone-700';
  }
}

function priorityLabel(priority: string): string {
  if (priority === 'very_high') return 'Very High';
  if (priority === 'high') return 'High';
  return 'Moderate';
}

export function GuidePage() {
  const { exam, loading: examLoading } = useActiveExam();
  const location = useLocation();

  const [syllabus, setSyllabus] = useState<SyllabusTreeNodeOut[]>([]);
  const [syllabusLoading, setSyllabusLoading] = useState(true);
  const [openPapers, setOpenPapers] = useState<Record<string, boolean>>({});
  const [openSubjects, setOpenSubjects] = useState<Record<string, boolean>>({});
  const [highlightedTopicId, setHighlightedTopicId] = useState<string | null>(null);

  const [category, setCategoryState] = useState<CategoryCode>(() => getCategory());
  useEffect(() => {
    const onCat = (e: Event) => {
      const ce = e as CustomEvent<CategoryCode>;
      if (ce.detail) setCategoryState(ce.detail);
    };
    window.addEventListener('prep:category-change', onCat);
    return () => window.removeEventListener('prep:category-change', onCat);
  }, []);

  // Negative-Marking Calculator state
  const nm = exam?.negative_marking ?? 0.25;
  const [calcTotalQ, setCalcTotalQ] = useState(100);
  const [calcAttempted, setCalcAttempted] = useState(80);
  const [calcCorrect, setCalcCorrect] = useState(60);
  const [calcEstAccuracy, setCalcEstAccuracy] = useState(35);

  // Skill Test Checklist persisted in localStorage
  const [checkedSkills, setCheckedSkills] = useState<Record<string, boolean>>(() =>
    getSkillChecklist()
  );

  const initialHashRef = useRef(location.hash);

  useEffect(() => {
    let active = true;
    setSyllabusLoading(true);
    api<SyllabusTreeNodeOut[]>('/syllabus')
      .then((tree) => {
        if (!active) return;
        setSyllabus(tree);
        if (tree.length > 0 && !initialHashRef.current) {
          setOpenPapers((prev) =>
            Object.keys(prev).length === 0 ? { [tree[0].id]: true } : prev
          );
        }
      })
      .catch(() => {
        // leave empty if offline
      })
      .finally(() => {
        if (active) setSyllabusLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  // Smooth-scroll to topic anchor when planner deep-links to /guide#<topic_id>
  useEffect(() => {
    if (!location.hash || syllabus.length === 0) return;
    const rawHash = location.hash.slice(1);
    const targetId = decodeURIComponent(rawHash);

    // Find parent paper & subject to expand automatically
    for (const paper of syllabus) {
      if (paper.id === targetId) {
        setOpenPapers((prev) => ({ ...prev, [paper.id]: true }));
        break;
      }
      for (const subj of paper.children) {
        if (subj.id === targetId) {
          setOpenPapers((prev) => ({ ...prev, [paper.id]: true }));
          setOpenSubjects((prev) => ({ ...prev, [subj.id]: true }));
          break;
        }
        for (const topic of subj.children) {
          if (topic.id === targetId) {
            setOpenPapers((prev) => ({ ...prev, [paper.id]: true }));
            setOpenSubjects((prev) => ({ ...prev, [subj.id]: true }));
            setHighlightedTopicId(topic.id);
            break;
          }
        }
      }
    }

    const timer = window.setTimeout(() => {
      const el = document.getElementById(targetId);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    }, 150);

    return () => window.clearTimeout(timer);
  }, [location.hash, syllabus]);

  // Keep calculator bounds valid
  const safeAttempted = Math.min(calcTotalQ, Math.max(0, calcAttempted));
  const safeCorrect = Math.min(safeAttempted, Math.max(0, calcCorrect));
  const calcWrong = safeAttempted - safeCorrect;
  const calcSkipped = calcTotalQ - safeAttempted;
  const calcNetScore = safeCorrect - nm * calcWrong;
  const calcNetPct = calcTotalQ > 0 ? (calcNetScore / calcTotalQ) * 100 : 0;

  const breakEvenPct = (nm / (1 + nm)) * 100;
  const estProb = Math.min(100, Math.max(0, calcEstAccuracy)) / 100;
  const estEv = estProb * 1 - (1 - estProb) * nm;

  const evRows = useMemo(
    () =>
      [4, 3, 2].map((k) => {
        const hitPct = (1 / k) * 100;
        const ev = (1 - nm * (k - 1)) / k;
        return { k, hitPct, ev };
      }),
    [nm]
  );

  const toggleSkillItem = (key: string) => {
    setCheckedSkills((prev) => {
      const next = { ...prev, [key]: !prev[key] };
      setSkillChecklist(next);
      return next;
    });
  };

  const papers = exam?.config?.papers ?? [];
  const sectionalPctMap = exam?.config?.sectional_qualifying_pct ?? {};
  const merit = exam?.config?.merit;
  const booklist = exam?.config?.booklist ?? [];
  const skillChecklist = exam?.config?.skill_test_checklist ?? [];

  const totalSkillItems = skillChecklist.reduce((acc, g) => acc + g.items.length, 0);
  const completedSkillItems = skillChecklist.reduce(
    (acc, g) =>
      acc +
      g.items.filter((_, idx) => Boolean(checkedSkills[`${g.area}::${idx}`])).length,
    0
  );

  if (examLoading && !exam) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-28 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800" />
        <div className="h-64 rounded-2xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-800" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header + Quick Jump Pills */}
      <div className="space-y-3">
        <div>
          <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-stone-900 dark:text-stone-50">
            {exam?.name ?? 'Exam'} — Prep Guide &amp; Syllabus
          </h1>
          <p className="text-xs sm:text-sm text-stone-500 dark:text-stone-400 mt-0.5">
            Exam pattern, negative-marking strategy, bilingual syllabus tracker, booklist &amp;
            skill-test checklist.
          </p>
        </div>

        <div className="flex flex-wrap gap-2 text-xs">
          {[
            { href: '#section-pattern', label: 'Exam Pattern' },
            { href: '#section-calculator', label: 'Negative-Marking Calculator' },
            { href: '#section-syllabus', label: 'Syllabus Checklist' },
            { href: '#section-guide', label: 'Strategy Guide' },
            { href: '#section-booklist', label: 'Booklist & Skill Test' },
          ].map((item) => (
            <a
              key={item.href}
              href={item.href}
              className="px-3 py-1.5 rounded-full bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200 hover:border-teal-600 hover:text-teal-700 dark:hover:text-teal-300 font-medium transition-colors"
            >
              {item.label}
            </a>
          ))}
        </div>
      </div>

      {/* 1. EXAM PATTERN, SECTIONAL QUALIFYING, MERIT & TIE-BREAKERS */}
      <section
        id="section-pattern"
        className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 sm:p-6 space-y-5 shadow-sm"
      >
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-lg font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
            <span>Exam Pattern &amp; Qualifying Rules</span>
            <InfoTip
              title="Exam Pattern & Qualifying Rules"
              align="left"
              text="OPSC ASO merit is calculated on 400 written marks (Papers I–III) with −0.25 negative marking. Paper IV Computer Skill Test is qualifying only (40% = 20/50 marks)."
            />
          </h2>
          <div className="flex flex-wrap gap-2 text-xs">
            <span className="px-2.5 py-1 rounded-full bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300 font-semibold border border-teal-200/80 dark:border-teal-800">
              Written Total: {exam?.total_written_marks ?? 400} Marks
            </span>
            <span className="px-2.5 py-1 rounded-full bg-rose-50 dark:bg-rose-950/60 text-rose-800 dark:text-rose-300 font-semibold border border-rose-200/80 dark:border-rose-800">
              Negative Marking: −{nm}
            </span>
          </div>
        </div>

        {/* Papers Table */}
        {papers.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-sm border-collapse">
              <thead>
                <tr className="border-b border-stone-200 dark:border-stone-800 text-xs uppercase text-stone-500 dark:text-stone-400">
                  <th className="text-left py-2.5 px-3">Paper</th>
                  <th className="text-right py-2.5 px-3">Questions</th>
                  <th className="text-right py-2.5 px-3">Marks</th>
                  <th className="text-right py-2.5 px-3">Duration</th>
                  <th className="text-right py-2.5 px-3">Pace</th>
                  <th className="text-left py-2.5 px-3">Notes</th>
                </tr>
              </thead>
              <tbody>
                {papers.map((p) => (
                  <tr
                    key={p.code}
                    className="border-b border-stone-100 dark:border-stone-800/70"
                  >
                    <td className="py-3 px-3">
                      <div className="font-semibold text-stone-900 dark:text-stone-100">
                        {formatPaperCode(p.code)}: {p.title}
                      </div>
                      {p.sections && p.sections.length > 1 && (
                        <div className="text-xs text-stone-500 dark:text-stone-400 mt-0.5">
                          {p.sections.map((s) => `${s.name} (${s.marks})`).join(' · ')}
                        </div>
                      )}
                    </td>
                    <td className="py-3 px-3 text-right font-mono">{p.questions}</td>
                    <td className="py-3 px-3 text-right font-mono font-semibold">{p.marks}</td>
                    <td className="py-3 px-3 text-right">{p.duration_min} min</td>
                    <td className="py-3 px-3 text-right font-mono text-xs text-stone-500">
                      {p.sec_per_question ? `${p.sec_per_question}s/Q` : 'Practical'}
                    </td>
                    <td className="py-3 px-3 text-xs">
                      {p.qualifying_only ? (
                        <span className="inline-flex px-2 py-0.5 rounded-full bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 font-semibold border border-amber-200 dark:border-amber-800">
                          Qualifying ({p.qualifying_pct ?? 40}% / {p.qualifying_marks ?? 20}m)
                        </span>
                      ) : (
                        <span className="inline-flex px-2 py-0.5 rounded-full bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300 font-medium">
                          Merit Paper
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Sectional Qualifying & Merit Rules side by side */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-1">
          {Object.keys(sectionalPctMap).length > 0 && (
            <div className="rounded-xl bg-cream-50 dark:bg-stone-800/50 border border-stone-200/80 dark:border-stone-800 p-4 space-y-2.5">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
                  <span>Sectional Qualifying Minimums</span>
                  <InfoTip
                    title="Sectional Cutoffs"
                    align="left"
                    text="You must clear your category's qualifying percentage in EVERY written paper individually after negative marking (e.g., UR/SEBC requires ≥35/100 in P-I & P-II and ≥70/200 in P-III)."
                  />
                </h3>
                <span className="text-xs text-teal-700 dark:text-teal-400 font-semibold">
                  Category: {category}
                </span>
              </div>
              <div className="grid grid-cols-5 gap-2 text-center">
                {Object.entries(sectionalPctMap).map(([cat, pct]) => {
                  const mine = cat === category;
                  return (
                    <div
                      key={cat}
                      className={`rounded-lg py-2 px-1 border ${
                        mine
                          ? 'bg-teal-700 text-white border-teal-700 shadow-sm'
                          : 'bg-white dark:bg-stone-900 border-stone-200 dark:border-stone-700 text-stone-800 dark:text-stone-200'
                      }`}
                    >
                      <div className="text-[11px] font-semibold">{cat}</div>
                      <div className="text-sm font-bold font-mono">{pct}%</div>
                    </div>
                  );
                })}
              </div>
              <p className="text-xs text-stone-500 dark:text-stone-400">
                Candidates must qualify independently in each written paper/section as per category
                cutoffs.
              </p>
            </div>
          )}

          {merit && (
            <div className="rounded-xl bg-cream-50 dark:bg-stone-800/50 border border-stone-200/80 dark:border-stone-800 p-4 space-y-2">
              <h3 className="text-sm font-bold text-stone-900 dark:text-stone-100">
                Merit &amp; Tie-Breaker Rules
              </h3>
              <p className="text-xs sm:text-sm text-stone-700 dark:text-stone-300">
                <strong>Merit Basis:</strong> {merit.basis}
              </p>
              {merit.tie_breakers && merit.tie_breakers.length > 0 && (
                <ol className="list-decimal pl-5 space-y-1 text-xs text-stone-600 dark:text-stone-300">
                  {merit.tie_breakers.map((tb, idx) => (
                    <li key={idx}>{tb}</li>
                  ))}
                </ol>
              )}
            </div>
          )}
        </div>
      </section>

      {/* 2. INTERACTIVE NEGATIVE-MARKING CALCULATOR */}
      <section
        id="section-calculator"
        className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 sm:p-6 space-y-5 shadow-sm"
      >
        <div>
          <h2 className="text-lg font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
            <span>Interactive Negative-Marking Calculator (−{nm})</span>
            <InfoTip
              title="Negative-Marking & EV Calculator"
              align="left"
              text="Use the sliders to compute net marks (Right − 0.25 × Wrong) and test when guessing pays off. At −0.25, 20% accuracy is break-even and a true 50-50 yields +0.375 marks/question."
            />
          </h2>
          <p className="text-xs sm:text-sm text-stone-500 dark:text-stone-400 mt-0.5">
            Model net scores, compare elimination expected value, and check your personal guessing
            break-even threshold.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Part A: Net Score Simulator */}
          <div className="rounded-xl bg-cream-50 dark:bg-stone-800/50 border border-stone-200/80 dark:border-stone-800 p-4 space-y-3.5">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-stone-900 dark:text-stone-100">
                A. Net Score Simulator
              </h3>
              <div className="flex gap-1">
                {[50, 100, 200].map((q) => (
                  <button
                    key={q}
                    type="button"
                    onClick={() => {
                      setCalcTotalQ(q);
                      setCalcAttempted((prev) => Math.min(q, prev));
                      setCalcCorrect((prev) => Math.min(q, prev));
                    }}
                    className={`px-2 py-0.5 rounded text-[11px] font-semibold ${
                      calcTotalQ === q
                        ? 'bg-teal-700 text-white'
                        : 'bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-700 text-stone-600 dark:text-stone-300'
                    }`}
                  >
                    {q}Q
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-2">
              <div className="flex justify-between text-xs font-medium">
                <span>Attempted</span>
                <span className="font-mono font-bold">
                  {safeAttempted} / {calcTotalQ}
                </span>
              </div>
              <input
                type="range"
                min={0}
                max={calcTotalQ}
                value={safeAttempted}
                onChange={(e) => {
                  const next = Number(e.target.value);
                  setCalcAttempted(next);
                  if (calcCorrect > next) setCalcCorrect(next);
                }}
                className="w-full accent-teal-700"
              />
            </div>

            <div className="space-y-2">
              <div className="flex justify-between text-xs font-medium">
                <span>Correct</span>
                <span className="font-mono font-bold text-emerald-700 dark:text-emerald-400">
                  {safeCorrect} (Wrong: {calcWrong})
                </span>
              </div>
              <input
                type="range"
                min={0}
                max={safeAttempted}
                value={safeCorrect}
                onChange={(e) => setCalcCorrect(Number(e.target.value))}
                className="w-full accent-emerald-600"
              />
            </div>

            <div className="rounded-xl bg-white dark:bg-stone-900 border border-stone-200 dark:border-stone-700 p-3 flex items-center justify-between">
              <div>
                <div className="text-[11px] uppercase font-semibold text-stone-500">Net Score</div>
                <div className="text-2xl font-bold font-mono text-teal-700 dark:text-teal-400">
                  {calcNetScore.toFixed(2)}
                </div>
                <div className="text-[11px] text-stone-400">
                  −{(calcWrong * nm).toFixed(2)} penalty · {calcSkipped} skipped
                </div>
              </div>
              <div className="text-right">
                <div className="text-xl font-bold font-mono text-stone-900 dark:text-stone-100">
                  {calcNetPct.toFixed(1)}%
                </div>
                <div className="text-[11px] text-stone-500">of {calcTotalQ}</div>
              </div>
            </div>
          </div>

          {/* Part B: Expected Value Table */}
          <div className="rounded-xl bg-cream-50 dark:bg-stone-800/50 border border-stone-200/80 dark:border-stone-800 p-4 space-y-3">
            <h3 className="text-sm font-bold text-stone-900 dark:text-stone-100">
              B. Elimination Expected Value
            </h3>
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr className="border-b border-stone-200 dark:border-stone-700 text-stone-500">
                  <th className="text-left py-1.5">Options Left</th>
                  <th className="text-right py-1.5">Hit %</th>
                  <th className="text-right py-1.5">EV / Guess</th>
                </tr>
              </thead>
              <tbody>
                {evRows.map((row) => (
                  <tr key={row.k} className="border-b border-stone-200/60 dark:border-stone-800">
                    <td className="py-2 font-semibold text-stone-800 dark:text-stone-200">
                      {row.k} options{' '}
                      <span className="font-normal text-stone-400">
                        ({row.k === 2 ? '50-50' : row.k === 3 ? 'elim 1' : 'blind'})
                      </span>
                    </td>
                    <td className="py-2 text-right font-mono">{row.hitPct.toFixed(1)}%</td>
                    <td
                      className={`py-2 text-right font-mono font-bold ${
                        row.ev >= 0
                          ? 'text-emerald-700 dark:text-emerald-400'
                          : 'text-rose-600 dark:text-rose-400'
                      }`}
                    >
                      {row.ev >= 0 ? `+${row.ev.toFixed(4).replace(/0+$/, '').replace(/\.$/, '')}` : row.ev.toFixed(4)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="text-[11px] text-stone-500 dark:text-stone-400 leading-relaxed">
              At −{nm}, eliminating 2 wrong options (50-50) yields{' '}
              <strong>+{(evRows.find((r) => r.k === 2)?.ev ?? 0.375).toFixed(3)}</strong> expected
              marks per question — always attempt strong 50-50s unless your real accuracy lags.
            </p>
          </div>

          {/* Part C: Personal Estimated Accuracy vs Break-even */}
          <div className="rounded-xl bg-cream-50 dark:bg-stone-800/50 border border-stone-200/80 dark:border-stone-800 p-4 space-y-3.5">
            <h3 className="text-sm font-bold text-stone-900 dark:text-stone-100">
              C. Your Accuracy vs Break-Even
            </h3>

            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs font-medium">
                <span>Your Estimated Accuracy</span>
                <div className="flex items-center gap-1">
                  <input
                    type="number"
                    min={0}
                    max={100}
                    value={calcEstAccuracy}
                    onChange={(e) =>
                      setCalcEstAccuracy(Math.min(100, Math.max(0, Number(e.target.value))))
                    }
                    className="w-16 h-7 px-2 rounded-lg border border-stone-300 dark:border-stone-700 bg-white dark:bg-stone-900 text-right font-mono text-xs font-bold"
                  />
                  <span>%</span>
                </div>
              </div>
              <input
                type="range"
                min={0}
                max={100}
                value={calcEstAccuracy}
                onChange={(e) => setCalcEstAccuracy(Number(e.target.value))}
                className="w-full accent-teal-700"
              />
            </div>

            <div
              className={`rounded-xl p-3 border ${
                estEv >= 0
                  ? 'bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-800 text-emerald-900 dark:text-emerald-200'
                  : 'bg-rose-50 dark:bg-rose-950/40 border-rose-200 dark:border-rose-800 text-rose-900 dark:text-rose-200'
              }`}
            >
              <div className="flex items-baseline justify-between">
                <span className="text-xs font-semibold">EV per attempt</span>
                <span className="text-xl font-bold font-mono">
                  {estEv >= 0 ? `+${estEv.toFixed(3)}` : estEv.toFixed(3)}
                </span>
              </div>
              <div className="text-[11px] mt-1">
                Break-even accuracy at −{nm}: <strong>{breakEvenPct.toFixed(1)}%</strong>.{' '}
                {estEv > 0
                  ? 'Positive EV — worth attempting.'
                  : estEv === 0
                    ? 'Exactly break-even.'
                    : 'Negative EV — safer to skip.'}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* 3. BILINGUAL SYLLABUS CHECKLIST ACCORDION */}
      <section
        id="section-syllabus"
        className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 sm:p-6 space-y-4 shadow-sm"
      >
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-lg font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
              <span>Syllabus Checklist &amp; Mastery</span>
              <InfoTip
                title="Syllabus Mastery %"
                align="left"
                text="Mastery % tracks published flashcards in each topic that have reached FSRS Review state with ≥7 days stability. Click Cards or PYQs on any topic to drill it directly."
              />
            </h2>
            <p className="text-xs text-stone-500 dark:text-stone-400">
              English &amp; Odia (ଓଡ଼ିଆ) topic hierarchy with live flashcard mastery and PYQ counts.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => {
                const pMap: Record<string, boolean> = {};
                const sMap: Record<string, boolean> = {};
                for (const p of syllabus) {
                  pMap[p.id] = true;
                  for (const s of p.children) sMap[s.id] = true;
                }
                setOpenPapers(pMap);
                setOpenSubjects(sMap);
              }}
              className="text-xs font-semibold text-teal-700 dark:text-teal-400 hover:underline"
            >
              Expand All
            </button>
            <span className="text-stone-300 dark:text-stone-700">|</span>
            <button
              type="button"
              onClick={() => {
                setOpenPapers({});
                setOpenSubjects({});
              }}
              className="text-xs font-medium text-stone-500 hover:underline"
            >
              Collapse All
            </button>
          </div>
        </div>

        {syllabusLoading ? (
          <div className="h-40 rounded-xl bg-stone-100 dark:bg-stone-800 animate-pulse" />
        ) : syllabus.length === 0 ? (
          <p className="text-sm text-stone-500">No syllabus nodes loaded.</p>
        ) : (
          <div className="space-y-3">
            {syllabus.map((paper) => {
              const pOpen = Boolean(openPapers[paper.id]);
              return (
                <div
                  key={paper.id}
                  id={paper.id}
                  className="rounded-xl border border-stone-200 dark:border-stone-800 overflow-hidden"
                >
                  <button
                    type="button"
                    onClick={() =>
                      setOpenPapers((prev) => ({ ...prev, [paper.id]: !prev[paper.id] }))
                    }
                    className="w-full text-left px-4 py-3.5 bg-cream-50 dark:bg-stone-800/70 hover:bg-cream-200/50 dark:hover:bg-stone-800 flex items-center justify-between gap-3 transition-colors"
                  >
                    <div className="min-w-0">
                      <div className="font-bold text-sm sm:text-base text-stone-900 dark:text-stone-100">
                        {paper.title}
                        {paper.title_local && (
                          <span className="ml-2 font-normal text-stone-500 dark:text-stone-400">
                            ({paper.title_local})
                          </span>
                        )}
                      </div>
                      <div className="text-xs text-stone-500 dark:text-stone-400 mt-0.5">
                        {paper.card_count} cards · {paper.pyq_count} PYQs
                        {typeof paper.resource_count === 'number' && paper.resource_count > 0
                          ? ` · ${paper.resource_count} resources`
                          : ''}{' '}
                        · Mastery{' '}
                        <strong className="text-teal-700 dark:text-teal-400">
                          {paper.mastery_pct}%
                        </strong>
                      </div>
                    </div>

                    <div className="flex items-center gap-3 shrink-0">
                      <div className="hidden sm:block w-24 h-2 rounded-full bg-stone-200 dark:bg-stone-700 overflow-hidden">
                        <div
                          className="h-full bg-teal-600 dark:bg-teal-400"
                          style={{ width: `${Math.min(100, paper.mastery_pct)}%` }}
                        />
                      </div>
                      <svg
                        className={`w-4 h-4 text-stone-500 transition-transform ${
                          pOpen ? 'rotate-180' : ''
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

                  {pOpen && (
                    <div className="p-3 sm:p-4 space-y-2.5 bg-white dark:bg-stone-900 border-t border-stone-200 dark:border-stone-800">
                      {paper.children.map((subj) => {
                        const sOpen = Boolean(openSubjects[subj.id]);
                        return (
                          <div
                            key={subj.id}
                            id={subj.id}
                            className="rounded-xl border border-stone-200/80 dark:border-stone-800 overflow-hidden"
                          >
                            <button
                              type="button"
                              onClick={() =>
                                setOpenSubjects((prev) => ({
                                  ...prev,
                                  [subj.id]: !prev[subj.id],
                                }))
                              }
                              className="w-full text-left px-3.5 py-2.5 bg-stone-50/70 dark:bg-stone-800/40 hover:bg-stone-100/70 dark:hover:bg-stone-800/70 flex items-center justify-between gap-2"
                            >
                              <div className="min-w-0">
                                <div className="text-sm font-semibold text-stone-800 dark:text-stone-100">
                                  {subj.title}
                                  {subj.title_local && (
                                    <span className="ml-2 font-normal text-stone-500 dark:text-stone-400">
                                      ({subj.title_local})
                                    </span>
                                  )}
                                </div>
                                <div className="text-[11px] text-stone-500 dark:text-stone-400">
                                  {subj.children.length} topics · {subj.card_count} cards ·{' '}
                                  {subj.pyq_count} PYQs
                                  {typeof subj.resource_count === 'number' && subj.resource_count > 0
                                    ? ` · ${subj.resource_count} resources`
                                    : ''}{' '}
                                  · {subj.mastery_pct}% mastered
                                </div>
                              </div>
                              <svg
                                className={`w-4 h-4 text-stone-400 shrink-0 transition-transform ${
                                  sOpen ? 'rotate-180' : ''
                                }`}
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="2"
                              >
                                <path d="m6 9 6 6 6-6" strokeLinecap="round" strokeLinejoin="round" />
                              </svg>
                            </button>

                            {sOpen && (
                              <div className="divide-y divide-stone-100 dark:divide-stone-800">
                                {subj.children.map((topic) => {
                                  const isHighlighted = highlightedTopicId === topic.id;
                                  return (
                                    <div
                                      key={topic.id}
                                      id={topic.id}
                                      className={`px-3.5 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 transition-colors ${
                                        isHighlighted
                                          ? 'bg-amber-50 dark:bg-amber-950/40 ring-1 ring-inset ring-amber-400'
                                          : 'bg-white dark:bg-stone-900'
                                      }`}
                                    >
                                      <div className="space-y-1 min-w-0">
                                        <div className="flex flex-wrap items-center gap-2">
                                          <span className="text-sm font-medium text-stone-900 dark:text-stone-100">
                                            {topic.title}
                                          </span>
                                          {topic.title_local && (
                                            <span className="text-sm text-teal-800 dark:text-teal-300">
                                              {topic.title_local}
                                            </span>
                                          )}
                                          <span
                                            className={`text-[10px] font-semibold px-2 py-0.5 rounded-full border ${priorityBadgeClass(
                                              topic.priority
                                            )}`}
                                          >
                                            {priorityLabel(topic.priority)}
                                          </span>
                                        </div>
                                        <div className="flex flex-wrap items-center gap-3 text-xs text-stone-500 dark:text-stone-400">
                                          <span>{topic.card_count} cards</span>
                                          <span>{topic.pyq_count} PYQs</span>
                                          <span>~{topic.est_hours}h</span>
                                          <div className="flex items-center gap-1.5">
                                            <div className="w-16 h-1.5 rounded-full bg-stone-200 dark:bg-stone-700 overflow-hidden">
                                              <div
                                                className="h-full bg-teal-600 dark:bg-teal-400"
                                                style={{
                                                  width: `${Math.min(100, topic.mastery_pct)}%`,
                                                }}
                                              />
                                            </div>
                                            <span className="font-mono text-[11px]">
                                              {topic.mastery_pct}%
                                            </span>
                                          </div>
                                        </div>
                                      </div>

                                      <div className="flex flex-wrap items-center gap-2 shrink-0">
                                        <Link
                                          to={`/cards?mode=all&topic=${encodeURIComponent(topic.id)}`}
                                          className="px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300 hover:bg-teal-100 dark:hover:bg-teal-900/60"
                                        >
                                          Cards
                                        </Link>
                                        <Link
                                          to={`/pyqs?topic=${encodeURIComponent(topic.id)}`}
                                          className="px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-stone-100 dark:bg-stone-800 text-stone-700 dark:text-stone-200 hover:bg-stone-200 dark:hover:bg-stone-700"
                                        >
                                          PYQs
                                        </Link>
                                        <Link
                                          to={`/resources?node=${encodeURIComponent(topic.id)}`}
                                          className="px-2.5 py-1.5 rounded-lg text-xs font-semibold bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 hover:bg-amber-100 dark:hover:bg-amber-900/60"
                                        >
                                          Resources
                                        </Link>
                                      </div>
                                    </div>
                                  );
                                })}
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </section>

      {/* 4. PREP GUIDE MARKDOWN */}
      {exam?.prep_guide_markdown && (
        <section
          id="section-guide"
          className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 sm:p-7 shadow-sm"
        >
          <div className="markdown-prose">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {exam.prep_guide_markdown}
            </ReactMarkdown>
          </div>
        </section>
      )}

      {/* 5. BOOKLIST & PAPER IV COMPUTER SKILL TEST CHECKLIST */}
      <div id="section-booklist" className="grid grid-cols-1 lg:grid-cols-2 gap-5 items-start">
        {booklist.length > 0 && (
          <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 sm:p-6 space-y-4 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-lg font-bold text-stone-900 dark:text-stone-100">
                Recommended Booklist
              </h2>
              <Link
                to="/resources"
                className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-semibold bg-teal-700 hover:bg-teal-800 text-white transition-colors"
              >
                <span>Open Verified Resource Hub →</span>
              </Link>
            </div>
            <div className="space-y-4">
              {booklist.map((group) => (
                <div key={group.paper_code} className="space-y-2">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-teal-700 dark:text-teal-400">
                    {formatPaperCode(group.paper_code)}
                  </h3>
                  <ul className="space-y-2">
                    {group.items.map((book, idx) => (
                      <li
                        key={idx}
                        className="rounded-xl bg-cream-50 dark:bg-stone-800/50 border border-stone-200/70 dark:border-stone-800 p-3"
                      >
                        <div className="text-sm font-semibold text-stone-900 dark:text-stone-100">
                          {book.title}
                        </div>
                        <p className="text-xs text-stone-600 dark:text-stone-300 mt-0.5 leading-relaxed">
                          {book.note}
                        </p>
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </section>
        )}

        {skillChecklist.length > 0 && (
          <section className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 p-5 sm:p-6 space-y-4 shadow-sm">
            <div className="flex items-center justify-between gap-2">
              <div>
                <h2 className="text-lg font-bold text-stone-900 dark:text-stone-100 inline-flex items-center gap-1.5">
                  <span>Paper IV Computer Skill Test Checklist</span>
                  <InfoTip
                    title="Paper IV Practical Checklist"
                    align="left"
                    text="Interactive hands-on checklist covering MS Windows, Word, Excel, PowerPoint, Access & Internet tasks for the 50-mark, 60-minute practical test. Checked items save automatically on your device."
                  />
                </h2>
                <p className="text-xs text-stone-500 dark:text-stone-400">
                  Saved locally on this device · Hands-on practical readiness
                </p>
              </div>
              <span className="px-2.5 py-1 rounded-full text-xs font-bold bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300 border border-teal-200 dark:border-teal-800 shrink-0">
                {completedSkillItems}/{totalSkillItems}
              </span>
            </div>

            <div className="space-y-4">
              {skillChecklist.map((group) => (
                <div key={group.area} className="space-y-2">
                  <h3 className="text-xs font-bold uppercase tracking-wider text-amber-800 dark:text-amber-300">
                    {group.area}
                  </h3>
                  <ul className="space-y-2">
                    {group.items.map((itemText, idx) => {
                      const key = `${group.area}::${idx}`;
                      const checked = Boolean(checkedSkills[key]);
                      return (
                        <li key={key}>
                          <label className="flex items-start gap-3 p-2.5 rounded-xl bg-cream-50/70 dark:bg-stone-800/40 border border-stone-200/70 dark:border-stone-800 cursor-pointer hover:border-teal-500 transition-colors">
                            <input
                              type="checkbox"
                              checked={checked}
                              onChange={() => toggleSkillItem(key)}
                              className="mt-0.5 w-4 h-4 rounded accent-teal-700 shrink-0"
                            />
                            <span
                              className={`text-xs sm:text-sm leading-snug ${
                                checked
                                  ? 'line-through text-stone-400 dark:text-stone-500'
                                  : 'text-stone-800 dark:text-stone-200'
                              }`}
                            >
                              {itemText}
                            </span>
                          </label>
                        </li>
                      );
                    })}
                  </ul>
                </div>
              ))}
            </div>
          </section>
        )}
      </div>
    </div>
  );
}
