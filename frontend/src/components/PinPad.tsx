import { useEffect } from 'react';

interface PinPadProps {
  value: string;
  onChange: (next: string) => void;
  onSubmit: () => void;
  disabled?: boolean;
  error?: string | null;
  shakeKey?: number;
  minLength?: number;
  maxLength?: number;
}

export function PinPad({
  value,
  onChange,
  onSubmit,
  disabled = false,
  error = null,
  shakeKey = 0,
  minLength = 4,
  maxLength = 8,
}: PinPadProps) {
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (disabled) return;
      if (e.metaKey || e.ctrlKey || e.altKey) return;

      if (e.key >= '0' && e.key <= '9') {
        e.preventDefault();
        if (value.length < maxLength) {
          onChange(value + e.key);
        }
      } else if (e.key === 'Backspace') {
        e.preventDefault();
        if (value.length > 0) {
          onChange(value.slice(0, -1));
        }
      } else if (e.key === 'Escape') {
        e.preventDefault();
        onChange('');
      } else if (e.key === 'Enter') {
        e.preventDefault();
        if (value.length >= minLength) {
          onSubmit();
        }
      }
    };

    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [value, disabled, maxLength, minLength, onChange, onSubmit]);

  const appendDigit = (digit: string) => {
    if (disabled || value.length >= maxLength) return;
    onChange(value + digit);
  };

  const backspace = () => {
    if (disabled || value.length === 0) return;
    onChange(value.slice(0, -1));
  };

  const clear = () => {
    if (disabled) return;
    onChange('');
  };

  const dotCount = Math.max(minLength, Math.min(maxLength, Math.max(4, value.length)));
  const digits = ['1', '2', '3', '4', '5', '6', '7', '8', '9'];

  return (
    <div className="w-full max-w-xs mx-auto space-y-5">
      {/* PIN dots display */}
      <div
        key={shakeKey}
        className={`flex items-center justify-center gap-3 py-3 px-4 rounded-xl bg-cream-100 dark:bg-stone-800/80 border ${
          error
            ? 'border-rose-400 dark:border-rose-500 animate-shake'
            : 'border-stone-200 dark:border-stone-700'
        }`}
        aria-label={`PIN entered: ${value.length} digits`}
      >
        {Array.from({ length: dotCount }).map((_, idx) => {
          const filled = idx < value.length;
          return (
            <span
              key={idx}
              className={`w-3.5 h-3.5 rounded-full transition-all duration-150 ${
                filled
                  ? 'bg-teal-700 dark:bg-teal-400 scale-110'
                  : 'bg-stone-300 dark:bg-stone-600'
              }`}
            />
          );
        })}
      </div>

      {/* Numeric keypad */}
      <div className="grid grid-cols-3 gap-3">
        {digits.map((d) => (
          <button
            key={d}
            type="button"
            disabled={disabled}
            onClick={() => appendDigit(d)}
            className="h-14 rounded-xl text-xl font-semibold bg-white dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 hover:bg-cream-100 dark:hover:bg-stone-700 active:scale-95 transition-all shadow-sm disabled:opacity-50"
          >
            {d}
          </button>
        ))}

        <button
          type="button"
          disabled={disabled || value.length === 0}
          onClick={clear}
          className="h-14 rounded-xl text-xs font-semibold uppercase tracking-wide bg-stone-100 dark:bg-stone-800/70 border border-stone-200 dark:border-stone-700 text-stone-600 dark:text-stone-300 hover:bg-stone-200/70 dark:hover:bg-stone-700 active:scale-95 transition-all disabled:opacity-40"
        >
          Clear
        </button>

        <button
          type="button"
          disabled={disabled}
          onClick={() => appendDigit('0')}
          className="h-14 rounded-xl text-xl font-semibold bg-white dark:bg-stone-800 border border-stone-200 dark:border-stone-700 text-stone-900 dark:text-stone-100 hover:bg-cream-100 dark:hover:bg-stone-700 active:scale-95 transition-all shadow-sm disabled:opacity-50"
        >
          0
        </button>

        <button
          type="button"
          disabled={disabled || value.length === 0}
          onClick={backspace}
          aria-label="Backspace"
          className="h-14 rounded-xl flex items-center justify-center bg-stone-100 dark:bg-stone-800/70 border border-stone-200 dark:border-stone-700 text-stone-700 dark:text-stone-200 hover:bg-stone-200/70 dark:hover:bg-stone-700 active:scale-95 transition-all disabled:opacity-40"
        >
          <svg className="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M21 4H8l-7 8 7 8h13a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2Z" strokeLinecap="round" strokeLinejoin="round" />
            <path d="m18 9-6 6m0-6 6 6" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </button>
      </div>

      <button
        type="button"
        disabled={disabled || value.length < minLength}
        onClick={onSubmit}
        className="w-full min-h-[48px] rounded-xl font-semibold text-base bg-teal-700 hover:bg-teal-800 text-white shadow-sm active:scale-[0.99] transition-all disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {disabled ? 'Unlocking…' : 'Unlock'}
      </button>
    </div>
  );
}
