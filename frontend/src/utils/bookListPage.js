export const BOOK_LIST_PAGE_KEY = 'readingPal.bookListPage';

export function parseBookListPage(value) {
  if (value == null || value === '') return null;
  const n = Number(value);
  if (!Number.isInteger(n) || n < 1) return null;
  return n;
}

export function readStoredBookListPage(storage) {
  if (!storage) return null;
  try {
    return parseBookListPage(storage.getItem(BOOK_LIST_PAGE_KEY));
  } catch {
    return null;
  }
}

export function writeStoredBookListPage(storage, page) {
  if (!storage) return;
  try {
    storage.setItem(BOOK_LIST_PAGE_KEY, String(page));
  } catch {
    // sessionStorage can throw in private mode or when storage is full.
  }
}

export function initialBookListPage(searchParams, storage) {
  const fromUrl = parseBookListPage(searchParams?.get?.('page'));
  if (fromUrl) return fromUrl;
  return readStoredBookListPage(storage) || 1;
}

export function bookListSearchForPage(searchParams, page) {
  const next = new URLSearchParams(searchParams);
  if (page <= 1) next.delete('page');
  else next.set('page', String(page));
  return next;
}

export function clampBookListPage(page, total, pageSize) {
  const count = Number.isFinite(total) && total > 0 ? total : 0;
  const size = pageSize > 0 ? pageSize : 1;
  const maxPage = Math.max(1, Math.ceil(count / size));
  const current = parseBookListPage(page) || 1;
  return Math.min(current, maxPage);
}
