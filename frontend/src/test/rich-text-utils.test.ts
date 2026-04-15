import { describe, expect, it } from 'vitest';
import { coerceStoredRichText, plainTextToRichTextHtml, richTextToPlainText } from '../utils/richText';

describe('richText utils', () => {
  it('converts legacy plaintext into editor HTML paragraphs', () => {
    expect(plainTextToRichTextHtml('First line\nSecond line\n\nNext paragraph')).toBe(
      '<p>First line<br>Second line</p><p>Next paragraph</p>',
    );
  });

  it('keeps stored editor HTML unchanged when hydrating', () => {
    expect(coerceStoredRichText('<p><strong>Keep</strong> formatting</p>')).toBe(
      '<p><strong>Keep</strong> formatting</p>',
    );
  });

  it('normalizes nullish and empty values to an empty editor document', () => {
    expect(coerceStoredRichText(undefined)).toBe('<p></p>');
    expect(coerceStoredRichText('   ')).toBe('<p></p>');
  });

  it('strips editor markup when consumers need plain-text previews', () => {
    expect(richTextToPlainText('<p>Scene focus<br>Keep <strong>pressure</strong>.</p><ul><li>Beat one</li></ul>')).toBe(
      'Scene focus\nKeep pressure.\n- Beat one',
    );
  });
});
