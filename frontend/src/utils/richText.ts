const STORED_RICH_TEXT_PATTERN = /<\/(p|div|h[1-6]|ul|ol|li|blockquote|pre|code|strong|em|b|i)>|<br\s*\/?>/i;

function escapeHtml(value: string): string {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
}

function decodeHtmlEntities(value: string): string {
  return value
    .replaceAll('&nbsp;', ' ')
    .replaceAll('&amp;', '&')
    .replaceAll('&lt;', '<')
    .replaceAll('&gt;', '>')
    .replaceAll('&quot;', '"')
    .replaceAll('&#39;', "'");
}

export function isStoredRichText(value: string): boolean {
  return STORED_RICH_TEXT_PATTERN.test(value.trim());
}

export function plainTextToRichTextHtml(value: string): string {
  const normalized = value.replace(/\r\n?/g, '\n');
  if (!normalized.trim()) return '<p></p>';

  return normalized
    .split(/\n{2,}/)
    .map((paragraph) => paragraph.split('\n').map((line) => escapeHtml(line)).join('<br>'))
    .map((paragraph) => `<p>${paragraph || '<br>'}</p>`)
    .join('');
}

export function coerceStoredRichText(value: unknown): string {
  if (typeof value !== 'string') return '<p></p>';
  if (!value.trim()) return '<p></p>';
  return isStoredRichText(value) ? value : plainTextToRichTextHtml(value);
}

export function richTextToPlainText(value: unknown): string {
  if (typeof value !== 'string') return '';
  const normalized = value.replace(/\r\n?/g, '\n').trim();
  if (!normalized) return '';
  if (!isStoredRichText(normalized)) return normalized;

  return decodeHtmlEntities(
    normalized
      .replace(/<li\b[^>]*>/gi, '- ')
      .replace(/<br\s*\/?>/gi, '\n')
      .replace(/<\/(p|div|h[1-6]|blockquote|pre|li|ul|ol)>/gi, '\n')
      .replace(/<[^>]+>/g, ''),
  )
    .replace(/\u00a0/g, ' ')
    .replace(/\n{3,}/g, '\n\n')
    .trim();
}

export function prepareRichTextForStorage(value: string): string {
  return richTextToPlainText(value).length > 0 ? value : '';
}
