import { useEffect, useRef } from 'react';

type HotkeyMap = Record<string, (e: KeyboardEvent) => void>;

function isEditableElement(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  const tag = target.tagName;
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return true;
  if (target.isContentEditable) return true;
  return false;
}

export function useHotkeys(handlers: HotkeyMap, enabled = true): void {
  const ref = useRef<HotkeyMap>(handlers);
  ref.current = handlers;

  useEffect(() => {
    if (!enabled) return;

    const onKeyDown = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      if (isEditableElement(e.target)) return;

      const key = e.key === ' ' ? 'Space' : e.key.toLowerCase();
      const handler = ref.current[key] ?? ref.current[e.key];
      if (handler) {
        handler(e);
      }
    };

    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [enabled]);
}
