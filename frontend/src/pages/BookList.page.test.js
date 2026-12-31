import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import BookList from './BookList';
import { BOOK_LIST_PAGE_KEY } from '../utils/bookListPage';

function booksResponse(books, total) {
  return {
    ok: true,
    headers: {
      get: (name) => (name === 'X-Total-Count' ? String(total) : null),
    },
    json: async () => books,
    text: async () => JSON.stringify(books),
  };
}

describe('BookList page restore', () => {
  const originalFetch = global.fetch;

  beforeEach(() => {
    localStorage.setItem('authToken', 'test-token');
    sessionStorage.clear();
  });

  afterEach(() => {
    global.fetch = originalFetch;
    localStorage.clear();
    sessionStorage.clear();
  });

  test('opens on the stored page after the list is left and opened again', async () => {
    sessionStorage.setItem(BOOK_LIST_PAGE_KEY, '2');
    const urls = [];
    global.fetch = jest.fn(async (url) => {
      const requestUrl = String(url);
      urls.push(requestUrl);
      const skip = Number(new URL(requestUrl, 'http://localhost').searchParams.get('skip') || 0);
      return booksResponse(
        [{ id: `b-${skip}`, title: `Book at skip ${skip}`, status: 'completed' }],
        25
      );
    });

    const first = render(
      <MemoryRouter initialEntries={['/']}>
        <BookList />
      </MemoryRouter>
    );

    expect(await screen.findByText('Book at skip 10')).toBeTruthy();
    first.unmount();

    render(
      <MemoryRouter initialEntries={['/']}>
        <BookList />
      </MemoryRouter>
    );

    expect(await screen.findByText('Book at skip 10')).toBeTruthy();
    expect(urls.every((url) => url.includes('skip=10'))).toBe(true);
  });
});
