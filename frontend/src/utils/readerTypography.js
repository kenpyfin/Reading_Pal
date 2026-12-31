/** Shared type-size and line-spacing steps for the reader toolbar. */

export const FONT_SIZE_STEP = 1;
export const MIN_FONT_SIZE = 10;
export const MAX_FONT_SIZE = 32;
export const LINE_HEIGHT_STEP = 0.1;
export const MIN_LINE_HEIGHT = 1.2;
export const MAX_LINE_HEIGHT = 2.5;

export const BOOK_FONT_SIZE_DEFAULT = 18;
export const BOOK_LINE_HEIGHT_DEFAULT = 1.7;

/** Current guide card body is about 12px with 1.5 spacing. */
export const GUIDE_FONT_SIZE_DEFAULT = 12;
export const GUIDE_LINE_HEIGHT_DEFAULT = 1.5;

export function clampFontSize(size) {
  const value = Number(size);
  if (!Number.isFinite(value)) return MIN_FONT_SIZE;
  return Math.min(MAX_FONT_SIZE, Math.max(MIN_FONT_SIZE, Math.round(value)));
}

export function clampLineHeight(height) {
  const value = Number(height);
  if (!Number.isFinite(value)) return MIN_LINE_HEIGHT;
  const stepped = Math.round(value / LINE_HEIGHT_STEP) * LINE_HEIGHT_STEP;
  return parseFloat(Math.min(MAX_LINE_HEIGHT, Math.max(MIN_LINE_HEIGHT, stepped)).toFixed(2));
}

export function stepFontSize(size, delta) {
  return clampFontSize(Number(size) + delta * FONT_SIZE_STEP);
}

export function stepLineHeight(height, delta) {
  return clampLineHeight(Number(height) + delta * LINE_HEIGHT_STEP);
}

export function typographyForView(viewMode, bookTypography, guideTypography) {
  return viewMode === 'guide' ? guideTypography : bookTypography;
}

export function guideTypographyCssVars(fontSize, lineHeight) {
  const size = clampFontSize(fontSize);
  const spacing = clampLineHeight(lineHeight);
  return {
    '--guide-font-scale': String(size / GUIDE_FONT_SIZE_DEFAULT),
    '--guide-line-scale': String(spacing / GUIDE_LINE_HEIGHT_DEFAULT),
  };
}
