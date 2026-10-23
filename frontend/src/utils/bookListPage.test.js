import {
  BOOK_LIST_PAGE_KEY,
  bookListSearchForPage,
  clampBookListPage,
  initialBookListPage,
} from './bookListPage';

function memoryStorage(initial = {}) {
  const data = { ...initial };
  return {
    getItem: (key) => (Object.prototype.hasOwnProperty.call(data, key) ? data[key] : null),
    setItem: (key, value) => {
      data[key] = String(value);
    },
  };
}

describe('book list page', () => {
  test('prefers the page query over the stored page', () => {
    const storage = memoryStorage({ [BOOK_LIST_PAGE_KEY]: '4' });
    expect(initialBookListPage(new URLSearchParams('page=2'), storage)).toBe(2);
  });

  test('uses the stored page when the address has none', () => {
    const storage = memoryStorage({ [BOOK_LIST_PAGE_KEY]: '4' });
    expect(initialBookListPage(new URLSearchParams(), storage)).toBe(4);
  });

  test('starts at page 1 when nothing is stored', () => {
    expect(initialBookListPage(new URLSearchParams('page=foo'), memoryStorage())).toBe(1);
  });

  test('drops the page query on page 1 and sets it otherwise', () => {
    expect(bookListSearchForPage(new URLSearchParams('page=3'), 1).toString()).toBe('');
    expect(bookListSearchForPage(new URLSearchParams(), 3).get('page')).toBe('3');
  });

  test('clamps a page that is past the end of the library', () => {
    expect(clampBookListPage(9, 25, 10)).toBe(3);
    expect(clampBookListPage(1, 0, 10)).toBe(1);
  });
});
