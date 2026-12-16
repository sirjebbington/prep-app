export const CLOZE_RE = /\{\{c(\d+)::(.*?)(?:::(.*?))?\}\}/gs;

export interface ClozeSegment {
  type: 'text' | 'cloze';
  content: string;
  index?: number;
  hint?: string;
  revealed?: boolean;
}

export function hasCloze(text: string): boolean {
  CLOZE_RE.lastIndex = 0;
  return CLOZE_RE.test(text);
}

export function renderClozeSegments(text: string, reveal: boolean): ClozeSegment[] {
  const segments: ClozeSegment[] = [];
  CLOZE_RE.lastIndex = 0;
  let lastIndex = 0;
  let match: RegExpExecArray | null = CLOZE_RE.exec(text);

  while (match !== null) {
    if (match.index > lastIndex) {
      segments.push({
        type: 'text',
        content: text.slice(lastIndex, match.index),
      });
    }

    const clozeIdx = Number(match[1]);
    const answer = match[2] ?? '';
    const hint = match[3]?.trim() || undefined;

    segments.push({
      type: 'cloze',
      index: clozeIdx,
      content: reveal ? answer : hint ? `[${hint}]` : '[...]',
      hint,
      revealed: reveal,
    });

    lastIndex = match.index + match[0].length;
    match = CLOZE_RE.exec(text);
  }

  if (lastIndex < text.length) {
    segments.push({
      type: 'text',
      content: text.slice(lastIndex),
    });
  }

  return segments;
}
