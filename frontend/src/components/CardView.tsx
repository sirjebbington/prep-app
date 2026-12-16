import type { CardOut, ConfidenceLevel, RatingValue } from '../api/types';
import { hasCloze, renderClozeSegments } from '../lib/cloze';
import { formatPaperCode } from '../lib/format';
import { InfoTip } from './InfoTip';

interface CardViewProps {
  card: CardOut;
  revealed: boolean;
  onReveal: () => void;
  isBookmarked: boolean;
  onToggleBookmark: () => void;
  negativeMarking?: number;
  selectedOption: number | null;
  onSelectOption: (idx: number) => void;
  confidence: ConfidenceLevel | null;
  onSelectConfidence: (conf: ConfidenceLevel) => void;
  suggestedRating: RatingValue | null;
}

const CONFIDENCE_OPTIONS: Array<{
  value: ConfidenceLevel;
  label: string;
  hint: string;
}> = [
  { value: 'sure', label: 'Sure', hint: 'High certainty' },
  { value: 'fifty_fifty', label: '50-50', hint: '2 options left' },
  { value: 'guess', label: 'Guess', hint: 'Low certainty' },
  { value: 'skip', label: 'Skip', hint: '0 marks' },
];

const RATING_LABELS: Record<RatingValue, string> = {
  1: '1 Again',
  2: '2 Hard',
  3: '3 Good',
  4: '4 Easy',
};

const LETTERS = ['A', 'B', 'C', 'D', 'E', 'F'];

export function CardView({
  card,
  revealed,
  onReveal,
  isBookmarked,
  onToggleBookmark,
  negativeMarking = 0.25,
  selectedOption,
  onSelectOption,
  confidence,
  onSelectConfidence,
  suggestedRating,
}: CardViewProps) {
  const isMcq =
    card.card_type === 'mcq' &&
    Array.isArray(card.options) &&
    card.options.length > 0 &&
    card.correct_option_index !== null;
  const isCloze = card.card_type === 'cloze' || hasCloze(card.front);

  const mcqIsSkipped = isMcq && (confidence === 'skip' || selectedOption === null);
  const mcqIsCorrect =
    isMcq && !mcqIsSkipped && selectedOption === card.correct_option_index;

  const visibleTags = (card.tags ?? []).filter((t) => t !== 'bookmarked');

  return (
    <div className="rounded-2xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 shadow-sm overflow-hidden">
      {/* Top metadata header */}
      <div className="flex items-center justify-between gap-2 px-4 sm:px-6 py-3 border-b border-stone-100 dark:border-stone-800/80 bg-cream-50/70 dark:bg-stone-900/60">
        <div className="flex flex-wrap items-center gap-1.5 min-w-0">
          <span className="inline-flex items-center px-2 py-0.5 rounded-md text-[11px] font-semibold uppercase tracking-wide bg-stone-200/70 dark:bg-stone-800 text-stone-700 dark:text-stone-300">
            {card.card_type}
          </span>
          {card.paper_code && (
            <span className="inline-flex items-center px-2 py-0.5 rounded-md text-[11px] font-medium bg-teal-50 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300">
              {formatPaperCode(card.paper_code)}
            </span>
          )}
          {card.topic_title && (
            <span className="text-xs text-stone-500 dark:text-stone-400 truncate max-w-[200px] sm:max-w-[300px]">
              {card.topic_title}
            </span>
          )}
          {card.is_current_affairs && (
            <span className="inline-flex items-center px-2 py-0.5 rounded-md text-[11px] font-medium bg-amber-100/80 dark:bg-amber-950/70 text-amber-800 dark:text-amber-300">
              CA{card.event_month ? ` · ${card.event_month}` : ''}
            </span>
          )}
          {card.is_leech && (
            <span className="inline-flex items-center px-2 py-0.5 rounded-md text-[11px] font-semibold bg-rose-100 dark:bg-rose-950/70 text-rose-700 dark:text-rose-300">
              Leech · {card.lapses} lapses
            </span>
          )}
        </div>

        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            onToggleBookmark();
          }}
          aria-label={isBookmarked ? 'Remove bookmark' : 'Bookmark card'}
          title="Bookmark (B)"
          className={`min-w-[40px] min-h-[40px] inline-flex items-center justify-center rounded-lg transition-colors ${
            isBookmarked
              ? 'text-amber-600 dark:text-amber-400 bg-amber-50 dark:bg-amber-950/40'
              : 'text-stone-400 hover:text-stone-700 dark:hover:text-stone-200 hover:bg-stone-100 dark:hover:bg-stone-800'
          }`}
        >
          <svg
            className="w-5 h-5"
            viewBox="0 0 24 24"
            fill={isBookmarked ? 'currentColor' : 'none'}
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

      {/* Main Card Body */}
      <div
        className={`px-5 sm:px-7 py-6 space-y-5 ${!isMcq && !revealed ? 'cursor-pointer' : ''}`}
        onClick={() => {
          if (!isMcq && !revealed) {
            onReveal();
          }
        }}
      >
        {/* Front prompt */}
        <div className="text-base sm:text-lg font-medium leading-relaxed text-stone-900 dark:text-stone-100 whitespace-pre-wrap">
          {isCloze ? (
            renderClozeSegments(card.front, revealed).map((seg, i) =>
              seg.type === 'cloze' ? (
                <span
                  key={i}
                  className={
                    seg.revealed
                      ? 'inline-block px-2 py-0.5 mx-0.5 rounded-md font-semibold bg-teal-100 text-teal-900 dark:bg-teal-900/70 dark:text-teal-100 border border-teal-300 dark:border-teal-700'
                      : 'inline-block px-2.5 py-0.5 mx-0.5 rounded-md font-semibold bg-amber-100/90 text-amber-900 dark:bg-amber-950 dark:text-amber-200 border border-amber-300/80 dark:border-amber-700'
                  }
                >
                  {seg.content}
                </span>
              ) : (
                <span key={i}>{seg.content}</span>
              )
            )
          ) : (
            card.front
          )}
        </div>

        {/* MCQ Exam-Confidence Mode */}
        {isMcq && card.options && (
          <div className="space-y-4">
            {/* Confidence selector before reveal */}
            {!revealed && (
              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs text-stone-500 dark:text-stone-400">
                  <span className="font-semibold uppercase tracking-wide inline-flex items-center gap-1.5">
                    <span>Exam-Confidence Mode</span>
                    <InfoTip
                      title="Exam-Confidence Mode"
                      align="left"
                      text="Tag your certainty before checking: Sure (confident), 50-50 (eliminated 2 options → +0.375 expected marks at −0.25), Guess (low certainty), or Skip (0 marks). Your real net score is tracked in Stats."
                    />
                  </span>
                  <span>+1.00 right · −{negativeMarking} wrong</span>
                </div>
                <div className="grid grid-cols-4 gap-2">
                  {CONFIDENCE_OPTIONS.map((opt) => {
                    const active = confidence === opt.value;
                    return (
                      <button
                        key={opt.value}
                        type="button"
                        onClick={() => onSelectConfidence(opt.value)}
                        className={`min-h-[44px] px-2 py-1.5 rounded-xl border text-center transition-all ${
                          active
                            ? opt.value === 'skip'
                              ? 'bg-stone-800 text-white border-stone-800 dark:bg-stone-100 dark:text-stone-900 dark:border-stone-100 font-semibold shadow-sm'
                              : 'bg-teal-700 text-white border-teal-700 font-semibold shadow-sm'
                            : 'bg-cream-50 dark:bg-stone-800/70 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200 hover:border-teal-400'
                        }`}
                      >
                        <div className="text-xs sm:text-sm leading-tight">{opt.label}</div>
                        <div
                          className={`text-[10px] hidden sm:block ${
                            active
                              ? 'text-white/80 dark:text-stone-900/70'
                              : 'text-stone-400 dark:text-stone-500'
                          }`}
                        >
                          {opt.hint}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>
            )}

            {/* 4 Option Buttons */}
            <div className="space-y-2.5">
              {card.options.map((optText, idx) => {
                const isSelected = selectedOption === idx;
                const isRight = card.correct_option_index === idx;
                let btnClass =
                  'bg-white dark:bg-stone-900 border-stone-200 dark:border-stone-700 text-stone-800 dark:text-stone-200 hover:border-teal-500 hover:bg-teal-50/40 dark:hover:bg-teal-950/30';

                if (!revealed && isSelected) {
                  btnClass =
                    'bg-teal-50 dark:bg-teal-950/50 border-teal-600 dark:border-teal-400 text-teal-950 dark:text-teal-50 ring-1 ring-teal-600 dark:ring-teal-400';
                } else if (revealed) {
                  if (isRight) {
                    btnClass =
                      'bg-emerald-50 dark:bg-emerald-950/50 border-emerald-500 text-emerald-950 dark:text-emerald-100';
                  } else if (isSelected && !isRight) {
                    btnClass =
                      'bg-rose-50 dark:bg-rose-950/50 border-rose-500 text-rose-950 dark:text-rose-100';
                  } else {
                    btnClass =
                      'bg-stone-50/60 dark:bg-stone-900/40 border-stone-200/70 dark:border-stone-800 text-stone-500 dark:text-stone-400';
                  }
                }

                return (
                  <button
                    key={idx}
                    type="button"
                    disabled={revealed}
                    onClick={() => onSelectOption(idx)}
                    className={`w-full min-h-[48px] text-left px-4 py-3 rounded-xl border flex items-start gap-3 transition-all ${btnClass}`}
                  >
                    <span
                      className={`shrink-0 w-6 h-6 rounded-full text-xs font-bold inline-flex items-center justify-center mt-0.5 ${
                        revealed && isRight
                          ? 'bg-emerald-600 text-white'
                          : revealed && isSelected && !isRight
                            ? 'bg-rose-600 text-white'
                            : !revealed && isSelected
                              ? 'bg-teal-700 text-white'
                              : 'bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300'
                      }`}
                    >
                      {LETTERS[idx] ?? idx + 1}
                    </span>
                    <span className="text-sm sm:text-base leading-snug">{optText}</span>
                  </button>
                );
              })}
            </div>

            {!revealed && (
              <button
                type="button"
                onClick={onReveal}
                className="w-full min-h-[46px] rounded-xl font-semibold text-sm sm:text-base bg-teal-700 hover:bg-teal-800 text-white transition-colors shadow-sm"
              >
                {confidence === 'skip'
                  ? 'Skip & Reveal Answer (Space)'
                  : selectedOption !== null
                    ? 'Check Answer (Space)'
                    : 'Reveal Answer (Space)'}
              </button>
            )}

            {/* Feedback Banner after reveal */}
            {revealed && (
              <div
                className={`rounded-xl px-4 py-3 border flex flex-wrap items-center justify-between gap-2 text-sm ${
                  mcqIsSkipped
                    ? 'bg-stone-100 dark:bg-stone-800 border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200'
                    : mcqIsCorrect
                      ? 'bg-emerald-50 dark:bg-emerald-950/50 border-emerald-200 dark:border-emerald-800 text-emerald-900 dark:text-emerald-200'
                      : 'bg-rose-50 dark:bg-rose-950/50 border-rose-200 dark:border-rose-800 text-rose-900 dark:text-rose-200'
                }`}
              >
                <div className="font-semibold">
                  {mcqIsSkipped
                    ? 'Skipped (0.00 marks)'
                    : mcqIsCorrect
                      ? 'Correct! (+1.00 mark)'
                      : `Incorrect (−${negativeMarking.toFixed(2)} marks)`}
                  {confidence && confidence !== 'skip' && (
                    <span className="ml-2 font-normal opacity-80">
                      · Confidence: {confidence === 'fifty_fifty' ? '50-50' : confidence}
                    </span>
                  )}
                </div>
                {suggestedRating && (
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-white/80 dark:bg-stone-900/70 text-stone-800 dark:text-stone-100 border border-stone-200 dark:border-stone-700">
                    Suggested: {RATING_LABELS[suggestedRating]}
                  </span>
                )}
              </div>
            )}
          </div>
        )}

        {/* Tap to flip prompt for Basic & Cloze */}
        {!isMcq && !revealed && (
          <div className="pt-4">
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                onReveal();
              }}
              className="w-full min-h-[48px] rounded-xl border-2 border-dashed border-stone-300 dark:border-stone-700 text-stone-600 dark:text-stone-300 hover:border-teal-600 hover:text-teal-700 dark:hover:border-teal-500 dark:hover:text-teal-300 font-medium text-sm transition-colors"
            >
              Tap, swipe, or press Space to reveal answer
            </button>
          </div>
        )}

        {/* Revealed Answer Section */}
        {revealed && (
          <div className="pt-4 border-t border-stone-200 dark:border-stone-800 space-y-4">
            {!isMcq && card.back && (!isCloze || card.back.trim() !== card.front.trim()) && (
              <div className="space-y-1">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-teal-700 dark:text-teal-400">
                  Answer
                </div>
                <div className="text-base sm:text-lg font-semibold text-stone-900 dark:text-stone-50 whitespace-pre-wrap">
                  {card.back}
                </div>
              </div>
            )}

            {card.explanation && (
              <div className="rounded-xl bg-cream-100/90 dark:bg-stone-800/70 p-4 border border-stone-200/70 dark:border-stone-700/70 space-y-1">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-stone-500 dark:text-stone-400">
                  Explanation
                </div>
                <p className="text-sm leading-relaxed text-stone-800 dark:text-stone-200 whitespace-pre-wrap">
                  {card.explanation}
                </p>
              </div>
            )}

            {card.mnemonic_note && (
              <div className="rounded-xl bg-amber-50 dark:bg-amber-950/40 p-4 border border-amber-200 dark:border-amber-800/80 space-y-1">
                <div className="text-[11px] font-semibold uppercase tracking-wider text-amber-800 dark:text-amber-300">
                  Memory Hook / Mnemonic
                </div>
                <p className="text-sm leading-relaxed text-amber-950 dark:text-amber-100 whitespace-pre-wrap">
                  {card.mnemonic_note}
                </p>
              </div>
            )}

            {(card.source_url || card.source_ref || visibleTags.length > 0) && (
              <div className="flex flex-wrap items-center justify-between gap-2 pt-1 text-xs text-stone-500 dark:text-stone-400">
                <div className="flex flex-wrap items-center gap-1.5">
                  {visibleTags.map((tag) => (
                    <span
                      key={tag}
                      className="px-2 py-0.5 rounded-full bg-stone-100 dark:bg-stone-800 text-stone-600 dark:text-stone-300"
                    >
                      #{tag}
                    </span>
                  ))}
                  {card.source_ref && (
                    <span className="px-2 py-0.5 rounded-full bg-stone-100 dark:bg-stone-800 font-mono">
                      {card.source_ref}
                    </span>
                  )}
                </div>
                {card.source_url && (
                  <a
                    href={card.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1 text-teal-700 dark:text-teal-400 hover:underline font-medium"
                  >
                    <span>Source</span>
                    <svg className="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6M15 3h6v6M10 14 21 3" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                  </a>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
