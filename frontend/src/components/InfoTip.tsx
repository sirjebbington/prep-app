import React, { useEffect, useId, useRef, useState } from 'react';

export interface InfoTipProps {
  text: string;
  title?: string;
  align?: 'left' | 'center' | 'right';
  className?: string;
}

/**
 * Compact circular info ("i") button with a touch-and-hover popover.
 * Separates click-pinned state from hover/focus state so desktop hover-then-click
 * pins the popover open rather than immediately toggling it closed.
 */
export function InfoTip({ text, title, align = 'center', className = '' }: InfoTipProps) {
  const [pinned, setPinned] = useState(false);
  const [hovered, setHovered] = useState(false);
  const containerRef = useRef<HTMLSpanElement | null>(null);
  const tooltipId = useId();

  const open = pinned || hovered;

  useEffect(() => {
    if (!open) return;

    const handlePointerDown = (e: MouseEvent | TouchEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setPinned(false);
        setHovered(false);
      }
    };
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setPinned(false);
        setHovered(false);
      }
    };

    document.addEventListener('mousedown', handlePointerDown);
    document.addEventListener('touchstart', handlePointerDown, { passive: true });
    document.addEventListener('keydown', handleKeyDown);
    return () => {
      document.removeEventListener('mousedown', handlePointerDown);
      document.removeEventListener('touchstart', handlePointerDown);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [open]);

  const alignClass =
    align === 'left'
      ? 'left-0'
      : align === 'right'
        ? 'right-0'
        : 'left-1/2 -translate-x-1/2';

  const handleToggle = (e: React.MouseEvent<HTMLButtonElement>) => {
    e.preventDefault();
    e.stopPropagation();
    if (pinned) {
      setPinned(false);
      setHovered(false);
    } else {
      setPinned(true);
    }
  };

  return (
    <span
      ref={containerRef}
      className={`relative inline-flex items-center align-middle ${className}`}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
    >
      <button
        type="button"
        onClick={handleToggle}
        onFocus={() => setHovered(true)}
        onBlur={(e) => {
          if (!containerRef.current?.contains(e.relatedTarget as Node)) {
            setHovered(false);
          }
        }}
        aria-label={title ? `Info: ${title}` : 'More information'}
        aria-expanded={open}
        aria-describedby={open ? tooltipId : undefined}
        className="inline-flex items-center justify-center w-4 h-4 rounded-full border border-stone-400/80 dark:border-stone-500 bg-stone-100/90 dark:bg-stone-800 text-[10px] font-serif font-bold italic leading-none text-stone-600 dark:text-stone-300 hover:border-teal-600 hover:text-teal-700 hover:bg-teal-50 dark:hover:border-teal-400 dark:hover:text-teal-300 dark:hover:bg-teal-950/60 focus:outline-none focus:ring-2 focus:ring-teal-500/60 transition-colors shrink-0"
      >
        i
      </button>

      {open && (
        <span
          id={tooltipId}
          role="tooltip"
          onClick={(e) => e.stopPropagation()}
          className={`absolute top-full mt-2 z-50 w-64 sm:w-72 max-w-[calc(100vw-2rem)] p-3 rounded-xl bg-stone-900 dark:bg-stone-800 text-stone-100 border border-stone-700/90 shadow-xl text-left text-xs font-normal normal-case tracking-normal leading-relaxed pointer-events-auto ${alignClass}`}
        >
          {title && (
            <span className="block font-semibold text-teal-300 mb-1 text-[11px] tracking-wide">
              {title}
            </span>
          )}
          <span className="block text-stone-200">{text}</span>
        </span>
      )}
    </span>
  );
}
