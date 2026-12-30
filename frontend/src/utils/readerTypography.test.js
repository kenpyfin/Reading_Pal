import {
  BOOK_FONT_SIZE_DEFAULT,
  BOOK_LINE_HEIGHT_DEFAULT,
  GUIDE_FONT_SIZE_DEFAULT,
  GUIDE_LINE_HEIGHT_DEFAULT,
  MAX_FONT_SIZE,
  MIN_FONT_SIZE,
  MAX_LINE_HEIGHT,
  MIN_LINE_HEIGHT,
  clampFontSize,
  clampLineHeight,
  guideTypographyCssVars,
  stepFontSize,
  stepLineHeight,
  typographyForView,
} from './readerTypography';

describe('reader typography', () => {
  test('keeps book and guide defaults independent', () => {
    expect(BOOK_FONT_SIZE_DEFAULT).toBe(18);
    expect(BOOK_LINE_HEIGHT_DEFAULT).toBe(1.7);
    expect(GUIDE_FONT_SIZE_DEFAULT).toBe(12);
    expect(GUIDE_LINE_HEIGHT_DEFAULT).toBe(1.5);
  });

  test('steps and clamps font size', () => {
    expect(stepFontSize(18, 1)).toBe(19);
    expect(stepFontSize(MIN_FONT_SIZE, -1)).toBe(MIN_FONT_SIZE);
    expect(stepFontSize(MAX_FONT_SIZE, 1)).toBe(MAX_FONT_SIZE);
    expect(clampFontSize(9)).toBe(MIN_FONT_SIZE);
    expect(clampFontSize(40)).toBe(MAX_FONT_SIZE);
  });

  test('steps and clamps line height', () => {
    expect(stepLineHeight(1.7, 1)).toBe(1.8);
    expect(stepLineHeight(MIN_LINE_HEIGHT, -1)).toBe(MIN_LINE_HEIGHT);
    expect(stepLineHeight(MAX_LINE_HEIGHT, 1)).toBe(MAX_LINE_HEIGHT);
    expect(clampLineHeight(1.24)).toBe(1.2);
  });

  test('toolbar values follow the open view', () => {
    const book = { fontSize: 20, lineHeight: 1.8 };
    const guide = { fontSize: 14, lineHeight: 1.6 };
    expect(typographyForView('original', book, guide)).toBe(book);
    expect(typographyForView('guide', book, guide)).toBe(guide);
  });

  test('guide CSS scale is 1 at the current default look', () => {
    expect(guideTypographyCssVars(GUIDE_FONT_SIZE_DEFAULT, GUIDE_LINE_HEIGHT_DEFAULT)).toEqual({
      '--guide-font-scale': '1',
      '--guide-line-scale': '1',
    });
    expect(guideTypographyCssVars(18, 1.8)['--guide-font-scale']).toBe('1.5');
    expect(guideTypographyCssVars(18, 1.8)['--guide-line-scale']).toBe('1.2');
  });
});
