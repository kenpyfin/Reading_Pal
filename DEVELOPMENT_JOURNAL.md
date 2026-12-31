# Development journal

Chronological log of meaningful implementation work: decisions, behavior changes, and where to look in the codebase. Agents and humans should **read relevant sections before** planning or changing related code, and **append an entry after** non-trivial work.

## 2026-12-31 — Production line promoted to GitHub main

- **What:** GitHub `main` now carries the production line through guide font and line-spacing controls, open Author Shortcut and Outsider Guide sections, EPUB spine and image repairs, book-list page restore, hidden reader guide prompts, and the three card-job prompts. The README showcase already on `main` is kept. Unused `frontend/nginx.conf` and `frontend/pages/BookList.js` stay deleted. PDF reformat safeguards from the working line stay in place.
- **Why:** `main` had stopped at the 2026-10-21 page-cap promote plus the README PRs, while production continued.
- **Where:** GitHub `main` via `promote/shipped-line-to-main` from `prod` (`5e3fd16`).
- **Notes:** Humanizer prompt rewrite, account caps, and the unfinished job tracker stay off this promote. Production deploy is unchanged.

## 2026-12-30 — Guide view font and line spacing on production

- **What:** In Guide, the reader bar A− / A+ and LH− / LH+ controls change the guide cards. In Original they still change the book. Guide starts at 12px and 1.5. Book stays at 18px and 1.7. Each view keeps its own size for the visit.
- **Why:** The same buttons stayed visible in Guide but only changed the hidden book text.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`, `frontend/src/utils/readerTypography.js`
- **Notes:** Promoted to `prod` from `af79120` on `feat/guide-font-controls`. Humanizer prompts and the unfinished job tracker stay off production. Deploy with `./deploy.sh --no-prune` in the production worktree.

## 2026-12-29 — Author Shortcut and Outsider Guide opened on production

- **What:** Author Shortcut and Outsider Guide are always-open sections on each reading-guide card. The Generate shortcut / Rewrite for a new reader buttons remain click-triggered. Nothing generates on its own.
- **Why:** The operator asked to put the open sections on the public site without shipping the Humanizer prompt rewrite or the uncommitted guide-generation job tracker.
- **Where:** `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`
- **Notes:** Promoted to `prod` from the frontend half of `067ca8c`. Backend prompt files in that commit stay off production. Deploy with `./deploy.sh --no-prune` in the production worktree.

## 2026-10-26 — EPUB images are read from the zip when the package omits them

- **What:** An image missing from the ebooklib package is read from the zip by its path, or by its filename when that name appears once. The chapter markdown then points at `/images/app/<hash>`.
- **Why:** `7.epub` loaded its chapters from the zip, but all 15 illustrations (`image_rsrc3HB.jpg` through `image_rsrc3HT.jpg`) were never package items. Image lookup only searched that table, so the reader kept the original filenames and no image files were written.
- **Where:** `pdf_service/parsers/document_parsers.py`, `tests/test_epub_images.py`, `docs/architecture.md`
- **Notes:** Production document worker only. Restart with `./scripts/pdf_service_host.sh restart` in the production worktree. The copy already in the library stays picture-less until `7.epub` is uploaded again. Dev reload does not own that worker.

## 2026-10-26 — EPUB spine files are read even when ebooklib drops their ids

- **What:** Spine entries that name a file (`part0000.xhtml`) are resolved to the package id, or read from the zip when that file is present. A spine document marked `properties="cover"` keeps its real id and file name, and plain HTML chapters are read as documents. Chapter text comes from the original file bytes. A failed upload is copied to the sibling `failed/` directory of `PDF_STORAGE_PATH` before the temp file is deleted.
- **Why:** Production opened `7.epub` after the contents-id repair, then skipped every spine id from `part0000.xhtml` through `part0034.xhtml` and returned no chapter text. ebooklib stores a document marked as a cover under the id `cover` and the name `cover.xhtml`, so the real spine id is gone. Its rebuilt HTML also replaces the chapter with a cover template. The failed upload was deleted with the temp file, so the bytes could not be inspected.
- **Where:** `pdf_service/parsers/document_parsers.py`, `pdf_service/app.py`, `tests/test_epub_spine.py`, `docs/architecture.md`, `docs/operations.md`
- **Notes:** Production document worker only. Restart with `./scripts/pdf_service_host.sh restart` in the production worktree. Dev reload does not own that worker. Failed copies land in `/home/ken/pdf_service_storage/failed/` on this host.

## 2026-10-23 — EPUB contents id that ebooklib cannot resolve is dropped

- **What:** If opening an EPUB raises `get_name` on a missing contents item, the spine `toc` id is removed and the file is opened once more, even when that id is still listed in the package. The earlier repair still drops an id that is absent from the package, or a contents file that is not in the zip.
- **Why:** `7.epub` still died on the production worker after the first repair. The log never dropped a contents id. ebooklib 0.20 calls `get_item_with_id(toc).get_name()` in `_load_spine`, and that lookup can be empty while the id remains in the package. One case is a contents document marked `properties="cover"`: ebooklib stores it as a cover and does not keep the manifest id.
- **Where:** `pdf_service/parsers/document_parsers.py`, `tests/test_epub_spine.py`, `docs/architecture.md`
- **Notes:** Production document worker only. Restart with `./scripts/pdf_service_host.sh restart` in the production worktree. Dev reload does not own that worker.

## 2026-10-23 — Book list keeps its page

- **What:** The book list restores the page you were on after you open a book, upload, or use Book List in the nav. The page is stored for this browser tab and written to `?page=` on `/` (page 1 omits the query). A stored page past the end of the library moves to the last page.
- **Why:** `currentPage` lived only in component state, so every return to the list remounted it at page 1.
- **Where:** `frontend/src/pages/BookList.js`, `frontend/src/utils/bookListPage.js`
- **Notes:** Branch `fix/book-list-keep-page`. Closing the tab clears the remembered page. A shared `/?page=3` link wins over the stored page.

## 2026-10-23 — Reader nav no longer opens Guide prompts

- **What:** Neither the signed-in reader nav nor the admin shell links to Guide prompts, and `/settings/prompts` is not a route. A direct visit falls through to the book list for a reader and to user management for an admin. `GET` and `PUT /api/auth/prompt-config` are unchanged, so an override already saved on an account still replaces the built-in generation and format prompts. The lens (custom angle, depth, emphasis) is unchanged.
- **Why:** Readers should steer a guide with the lens. The raw prompt text should not be a settings page.
- **Where:** `frontend/src/components/NavBar.js`, `frontend/src/App.js`, `docs/architecture.md`, `docs/knowledge_mapping.md`. `frontend/src/pages/PromptSettingsPage.js` remains in the tree and is not imported.
- **Notes:** Promoted to production on 2026-10-23 from `feat/hide-reader-guide-prompts` (`dae0e09`) onto `prod`. Account caps from `feat/new-account-limits` are not in this deploy. Clearing a saved override still requires the API; there is no screen for it.

## 2026-10-23 — Card prompt follows the three reading jobs

- **What:** The built-in format prompt now writes Signpost as what this stretch is about and why it is here, Read along as how the author proceeds while the page is open (including where a skim loses the thread), and Carry forward as what remains after the page is closed, in words the reader can say back. Author-craft and takeaways emphasis blocks, the per-card JSON instructions, and the field descriptions match those jobs. Lengths stay 1–2 sentences, 3–5 steps, and 2–3 sentences.
- **Why:** Those three jobs were the agreed reading standard for the always-visible card. The previous prompt asked only for arc, moves, and residue.
- **Where:** `backend/services/prompt_defaults.py`, `backend/services/llm_service.py`, `backend/models/reading_guide.py`, `docs/knowledge_mapping.md`, `tests/test_knowledge_mapping.py`
- **Notes:** A saved Guide prompts override still replaces the built-in text. Clearing that override is what picks up this wording. Existing generated cards are unchanged until a guide is regenerated. Included in the 2026-10-23 production promote. Account caps were not included.

## 2026-10-22 — README leads with the reading lens

- **What:** The README opening now presents Reading Pal as a lens-based reading roadmap. Custom guides follow the reader’s angle. Original text and figures stay beside the guide, with one-tap passage jumps, notes, and Q&A. Setup and service layout are unchanged.
- **Why:** The showcase should say what the product does that a generic summary does not: it keeps the author’s thought process and the source text.
- **Where:** `README.md`
- **Notes:** The requested line began “I reading tools”; the README says “AI reading tools.”

## 2026-10-21 — Reader page cut to one third

- **What:** The reader page budget dropped from 6,000 characters to 2,000. An image still costs half the budget, so a page holds 2,000 characters of text, 1,000 characters plus one image, or two images. Heading, fence, and long-word breaks still cannot pass the cap. Saved places still reopen by character offset.
- **Why:** After the two-screen cap shipped, a single page still took too much scrolling. The operator asked for one third of that length.
- **Where:** `frontend/src/utils/pageBoundaries.js`, `frontend/src/pages/BookView.js`, `backend/services/page_boundaries.py`, `frontend/scripts/check-page-boundaries.cjs`, `tests/test_page_boundaries.py`
- **Notes:** Promoted to production on 2026-10-21 from branch `feat/shorter-reader-page` (off `feat/epub-images-page-cap`). `./deploy.sh --no-prune` in the production worktree. Public traffic stays on port 3100.

## 2026-10-21 — EPUB images stay in the chapter, and a page is one scroll

- **What:** EPUB and converted MOBI/AZW images are written to `images/app` under a SHA-256 name and the chapter `<img>` is rewritten to `/images/app/<hash>` before markdown conversion. The merge step does not append those pictures again. Reader pages use a hard two-screen budget: 6,000 characters of text, one screen of text plus one image, or two images. A heading, code fence, or long word can move the break earlier and cannot push past the cap. The same budget is in `pageBoundaries.js` and `books.py`. Saved reading positions now include the character offset, and reopening uses that offset.
- **Why:** EPUB markdown pointed at zip-relative image paths and the files were never saved, so every picture 404ed. An 8,000-character page was three or four screens, and an image tag was barely counted.
- **Where:** `pdf_service/parsers/document_parsers.py`, `pdf_service/app.py`, `frontend/src/utils/pageBoundaries.js`, `frontend/src/pages/BookView.js`, `backend/api/books.py`, `tests/test_epub_images.py`, `tests/test_knowledge_mapping.py`, `frontend/scripts/check-page-boundaries.cjs`, `docs/architecture.md`
- **Notes:** Promoted to production on 2026-10-21 from branch `feat/epub-images-page-cap`. On 2026-10-21 the Colin Bryar *Working Backwards* markdown was rewritten in place: 26 pictures now point at `/images/app/<sha256>`, 12 files are on disk, and that guide's start/end offsets were shifted with the longer links. `../images/9781250267603.jpg` is not in the EPUB, so that one link is unchanged. The Bill Carr raw markdown was rewritten the same way; it has no book row. Other EPUB books whose source files are gone need a re-upload. This deploy restarts the production PDF worker, so new EPUB uploads extract images.

## 2026-10-08 — Wider reading column and jump lands on the section start

- **What:** The guide and the original text share one centered column, `min(1200px, calc(100% - 96px))`, so a wide screen keeps side space without the old 72-character measure. Jump to original text scrolls the stored section start to the top of the book pane. The yellow mark is the opening sentence at that start. A later key quote is no longer the scroll target. The **End of this section** marker is unchanged.
- **Why:** The 72-character column was too narrow for the whole page. The jump was centering the card quote, which often sits near the end of the section.
- **Where:** `frontend/src/pages/BookView.css`, `frontend/src/components/ReadingGuidePane.css`, `frontend/src/pages/BookView.js`, `frontend/src/utils/guideJump.js`, `frontend/scripts/check-guide-jump.cjs`
- **Notes:** Included in the 2026-10-21 production promote from `feat/epub-images-page-cap`. `node frontend/scripts/check-guide-jump.cjs`.

## 2026-10-08 — Reader follow-ups: measure, angle lens, section end

- **What:** On a wide screen the guide cards sit in a centered 72-character measure with at least 48px on each side. The toolbar stays full width, and the phone layout is unchanged. The Angle control only shows the lens of the current guide. **New guide…** is the only control that creates a guide. Jump to original text lands on the stored start, and skips ahead only when that start is a mid-sentence fragment. The yellow highlight searches the card quote inside the stored span (or the opening sentence of that span). An **End of this section** marker stays until the reader leaves the original, jumps from another card, or pages outside the span. If the end is on a later page, the landing page names that page and the marker is drawn when the reader reaches it.
- **Why:** The guide column ran edge to edge, Angle and New guide did the same create action, and Jump to original text sometimes skipped a clean opening or highlighted a repeated line.
- **Where:** `frontend/src/utils/guideJump.js`, `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`, `frontend/src/components/PromptConfigPopover.js`, `frontend/scripts/check-guide-jump.cjs`
- **Notes:** Branch `feat/reader-followups`, off `feat/reader-chrome`. Dev only. Check the jump helper with `node frontend/scripts/check-guide-jump.cjs`.

## 2026-10-06 — Reader chrome on feat/reader-chrome

- **What:** On a book, the top bar shows Book List, the title, a Guide crumb in guide mode, and a page progress ring. Selecting original text opens a Note / Ask bar on the selection, kept above the phone bottom bar. Add note, Ask LLM, all notes, the highlight note, and both bookmark dialogs use one Radix dialog. Note and Ask stay bottom sheets on a phone. The unused guide/book resizer is gone. The guide header is the completion count and the thin bar; section dots and the Current jump button are not rendered.
- **Why:** Phase 4 of the UI overhaul. The operator asked for this on its own branch so the previous reader can be restored by checking out `feat/reading-guide-chrome`.
- **Where:** `frontend/src/components/ReaderDialog.js`, `ReaderSelectionBar.js`, `ReaderProgressRing.js`, `NavBar.js`, `frontend/src/pages/BookView.js`, `AllNotesModal.js`, `NoteDisplayModal.js`, `ReadingGuidePane.js`
- **Notes:** Dev stack only. Production is unchanged. Unrelated uncommitted guide-chrome edits were left in `git stash` (`wip: guide chrome not part of reader chrome`) on the previous branch.

## 2026-10-02 — Reading guide labels and solid drawers

- **What:** The empty-guide action is **Generate reading guide** (empty state and the ⋯ menu). The per-card Outsider Guide action is **Rewrite for a new reader**, and **Regenerate** once that rewrite exists. Author Shortcut and Outsider Guide drawers use a solid `--color-bg` fill and a solid border. The reading-angle popover uses the same opaque fill.
- **Why:** “Generate roadmap” and “Generate guide” sounded like the same job. The drawers matched the card fill and used a dashed border, so they read as empty outlines, and the reading-angle popover had no fill of its own.
- **Where:** `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`
- **Notes:** Promoted to `prod` on 2026-10-03 from `feat/reading-guide-chrome`. **New guide…** is unchanged. EPUB image extraction is not in this deploy.

## 2026-10-02 — Phone and desktop reader chrome promoted to production

- **What:** The phone layout (library menu, reader bottom bar, guide cards, row actions, prompt fields, admin table, short landscape phones) and the in-flow desktop reader bar are on branch `prod`.
- **Why:** The operator asked to deploy the reviewed dev build to the public site.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`, `frontend/src/pages/BookList.js`, `frontend/src/utils/mobileLayout.js`, `frontend/src/components/NavBar.js`, `frontend/src/components/ReadingGuidePane.js`
- **Notes:** Promote with a fast-forward of `feat/mobile-phone-ui` onto `prod` in `/home/ken/big_storage/projects/reading_pal_6-prod`, then `./deploy.sh --no-prune`. Public traffic stays on port 3100. Dev stays on 3200.

## 2026-10-02 — Desktop reader bar in page flow

- **What:** On a desktop-width reader the toolbar is a full-width strip at the top of the pane, and the guide or book starts below it. It stays on one row: Menu and Guide/Original on the left, page controls in the center. Add Bookmark and Add note are in Menu. Text size and line spacing stay on the bar from 1200px wide and move into Menu below that. The phone bottom bar is unchanged.
- **Why:** The fixed toolbar covered the guide title and wrapped onto a second row on landscape desktop widths.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`, `frontend/src/utils/mobileLayout.js`
- **Notes:** Dev stack only. The 1200px cutoff matches `DESKTOP_FONT_ON_BAR_QUERY`.

## 2026-10-02 — Phone layout follow-through: prompts, admin table, landscape

- **What:** Guide prompt fields use 16px type so a phone does not zoom on focus, and the save and restore controls are 44px tall on a phone. The admin user table scrolls sideways inside its page. Phone chrome (collapsed nav, reader bottom bar, guide card layout) also applies when the screen is short and landscape, even if it is wider than 768px.
- **Why:** Those three items were the remaining phone-layout gaps. A landscape phone is often wider than 768px, so width alone left the desktop chrome in place.
- **Where:** `frontend/src/utils/mobileLayout.js`, `frontend/src/pages/PromptSettingsPage.css`, `frontend/src/pages/UserManagementPage.js`, `frontend/src/pages/UserManagementPage.css`, `frontend/src/index.css`, `frontend/src/components/NavBar.js`, `frontend/src/components/NavBar.css`, `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`
- **Notes:** The shared query is `(max-width: 768px), (max-height: 500px) and (orientation: landscape)`. Dev stack only. Production is unchanged.

## 2026-10-02 — Book list actions in a row menu

- **What:** Rename and Delete (or Cancel processing) are no longer buttons on the book row. Each row has a ⋯ control that opens a menu with those actions. While a rename or delete is in flight, the control shows … and stays disabled.
- **Why:** The always-visible actions, especially the full-width phone buttons, crowded the list.
- **Where:** `frontend/src/pages/BookList.js`, `frontend/src/index.css`
- **Notes:** Dev stack only. Offline and cached lists still disable the control.

## 2026-10-02 — Phone layout for library, reader, and guide cards

- **What:** Under 768px the nav collapses into a Menu that keeps Book List, Upload, Guide prompts, theme, and Logout on screen. Book rows show Rename and Delete without hover. The reader uses a bottom bar (Menu, page controls, Guide/Original) instead of the stacked top toolbar; bookmarks, notes, type size, line spacing, and reformat stay in Menu. Note and Ask open as bottom sheets. Guide cards keep Read this section full width and put graph, chat, shortcut, and outsider guide under More. Jump dots have a 44px target, and wide tables scroll sideways. Selecting text shows Note and Ask beside the selection.
- **Why:** The desktop chrome did not fit a phone, and hover-only row actions and an expanded reader toolbar blocked the page.
- **Where:** `frontend/public/index.html`, `frontend/src/components/NavBar.js`, `frontend/src/components/NavBar.css`, `frontend/src/index.css`, `frontend/src/pages/BookList.js`, `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`, `frontend/src/components/BookPane.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`
- **Notes:** Dev stack only (`http://10.0.1.22:3200`). Production worktree is unchanged. Prompt-page layout, the admin user table, and short landscape phones wider than 768px are still open.

## 2026-10-02 — Separate production worktree from the working copy

- **What:** Production runs from git worktree `/home/ken/big_storage/projects/reading_pal_6-prod` on branch `prod` (Compose project `reading_pal_6-prod`, ports 3100 / 8501 / 8502 / 8503). This checkout is development (`reading_pal_6-dev`, ports 3200 / 8601 / 8602 / 8603). `deploy.sh` refuses `STACK_ROLE=dev`. `reload_dev.sh` and `redeploy_app.sh` refuse `STACK_ROLE=prod`. The dev checkout does not start the MinerU worker unless `ALLOW_DEV_PDF_WORKER=1`.
- **Why:** `./reload_dev.sh` was rebuilding the same containers SWAG serves, so uncommitted work was production.
- **Where:** `deploy.sh`, `reload_dev.sh`, `redeploy_app.sh`, `scripts/pdf_service_host.sh`, `docs/operations.md`, `docker-compose.yml`
- **Notes:** Both checkouts share MongoDB and `PDF_STORAGE_PATH` / `MARKDOWN_PATH` / `IMAGES_PATH`. One GPU worker only, owned by production. `./deploy.sh --no-prune` skips the global Docker prune. Docker frontend builds drop the `react-app/jest` ESLint extend; a clean `npm install` otherwise fails on an unknown `jest/globals` environment.

## 2026-10-01 — Prompt settings page and markdown section breaks

- **What:** Added `/settings/prompts` so a signed-in user can read and replace the default reading-guide generation prompt and card format prompt. Overrides live on the user document and apply when a guide is created or regenerated. Reader page breaks and the knowledge map now also treat plain structural title lines (Chapter, Part, Section, front matter) as section starts. PDF and in-app reformat prompts promote those lines to ATX headings.
- **Why:** The prompts were hardcoded, and books whose extraction never emitted Markdown headings were split only by character count.
- **Where:** `backend/services/prompt_defaults.py`, `backend/services/llm_service.py`, `backend/services/knowledge_mapper.py`, `backend/api/auth_routes.py`, `backend/api/books.py`, `backend/db/mongodb.py`, `pdf_service/app.py`, `frontend/src/pages/PromptSettingsPage.js`, `frontend/src/pages/BookView.js`, `docs/architecture.md`, `docs/knowledge_mapping.md`, `tests/test_knowledge_mapping.py`
- **Notes:** Existing stored markdown is not rewritten, so bookmarks stay valid. Re-upload only if the prose view itself should render those titles as headings. Toolbar depth, emphasis, and custom angle are still appended after the saved prompts.

## 2026-10-01 — UI overhaul Phase 3: reading guide card hierarchy

- **What:** Roadmap cards now show Signpost as a title tag, Read along as a clickable accent thread, and Carry forward as a high-contrast callout. Author Shortcut and Outsider Guide sit in collapsed drawers at the bottom of the card. The toolbar progress row adds a Current jump and one dot per top-level card; the card in view is highlighted.
- **Why:** Option A fields were present but read as equal labeled blocks. The hierarchy should make the arc, the author moves, and the residue visually distinct, and make long roadmaps easier to scan.
- **Where:** `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`, `.cursor-task.ui-overhaul-phase3.md`
- **Notes:** No API or prompt change. Current jumps to the first incomplete top-level card. Nested cards stay inside their parent.

## 2026-10-01 — Local tester uses the existing Gmail account

- **What:** `POST /api/auth/dev/login` now signs in as the existing user `lgyhz1234@gmail.com` (override with `LOCAL_DEV_LOGIN_EMAIL`) instead of creating `dev.bypass@example.com`. The login page button says **Continue as lgyhz1234@gmail**. The Admin Login link was removed from that page; `/admin/login` is unchanged.
- **Why:** Local and LAN testing needed the real library, and the admin URL should not be advertised on the login page.
- **Where:** `backend/auth/local_dev.py`, `backend/api/auth_routes.py`, `backend/db/mongodb.py`, `frontend/src/pages/LoginPage.js`, `docker-compose.yml`, `docs/architecture.md`, `docs/operations.md`, `tests/test_local_dev_login.py`
- **Notes:** Lookup is by email only. The route does not create a user and does not rewrite `google_id`. Confirmed `lgyhz1234@gmail.com` already exists and is active. LAN/localhost and trusted-peer gates are unchanged.

## 2026-10-01 — Dev login on the LAN address

- **What:** The local-tester bypass now accepts a private LAN `Host` (this server is `10.0.1.22`), not only `localhost` / `127.0.0.1`. The login button uses the same private-IPv4 check.
- **Why:** The app is opened at `http://10.0.1.22:3100`. The previous gate hid the button and returned 404 for that host.
- **Where:** `backend/auth/local_dev.py`, `backend/api/auth_routes.py`, `frontend/src/pages/LoginPage.js`, `tests/test_local_dev_login.py`
- **Notes:** Public hostnames such as `readingpal.kenpyfin.com` are still rejected. The TCP peer must still be loopback or the Docker bridge.

## 2026-10-01 — Localhost login bypass

- **What:** Added `POST /api/auth/dev/login`, a localhost-only session for `dev.bypass@example.com`, and a **Continue as local tester** button on the login page. The frontend container now proxies `/api` and `/images` to the backend so that button (and the rest of the app) works on port 3100.
- **Why:** Google OAuth on localhost never reached the backend, and the registered callback is the production domain. Local UI testing needed a real user JWT without Google Cloud Console changes.
- **Where:** `backend/auth/local_dev.py`, `backend/api/auth_routes.py`, `frontend/serve_with_proxy.js`, `frontend/src/pages/LoginPage.js`, `frontend/Dockerfile`, `docker-compose.yml`
- **Notes:** Enabled when `ALLOW_LOCAL_DEV_LOGIN=true` (compose default). Rejects non-local Host headers and non-loopback/non-Docker-bridge peers with 404. This user is not the Google account, so the library starts empty. Set `ALLOW_LOCAL_DEV_LOGIN=false` to disable.

## 2026-07-12 — Mobile scroll and unified header hide

- **What:** Stabilized mobile Book View scrolling with a single active scroller per mode (guide: `.reading-guide-content` only; original: `.book-pane-body`), fixed shell `padding-top: 55px` without animation on navbar hide, and a shared hysteresis scroll-chrome controller (`mobileScrollChrome.js`) scoped to the active reader container. NavBar hide now drives guide actions bar hide together via `mobileChromeHidden`. Added touch scroll CSS (`overscroll-behavior: contain`, `-webkit-overflow-scrolling: touch`).
- **Why:** Nested scrollers, animated padding-top on hide, and document-wide scroll listeners caused uneven scrolling, position jumps, and split chrome (NavBar hid while guide actions scrolled away).
- **Where:** `frontend/src/utils/mobileScrollChrome.js`, `frontend/src/components/NavBar.js`, `frontend/src/App.js`, `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`, `frontend/src/index.css`

## 2026-07-03 — Offline book list pagination

- **What:** Book list pagination works offline by accumulating books across online page fetches into `allBooks` in the IndexedDB snapshot, then client-slicing cached rows when offline. Rename/delete stay disabled offline; banner copy updated.
- **Why:** Offline mode previously showed one flat merged list with pagination disabled; users with many books could not browse cached pages without a connection.
- **Where:** `frontend/src/utils/offlineBookCache.js`, `frontend/src/pages/BookList.js`
- **Notes:** Only pages visited while online are cached; offline page count reflects cached books, not server total.


Use a reverse-chronological list (newest first). Each entry should be short and include:

- **Date** (ISO: YYYY-MM-DD)
- **What** — feature, fix, or change
- **Why** — problem or goal (one or two sentences)
- **Where** — main paths, modules, or services touched
- **Notes** — env vars, migrations, follow-ups (optional)

### Template (copy below the line)

```
## YYYY-MM-DD — Short title

- **What:** …
- **Why:** …
- **Where:** `path/or/module` …
- **Notes:** … (optional)
```

---

## Entries

## 2026-10-01 — UI overhaul Phase 2: compact prompt configuration

- **What:** Replaced the new-guide modal with a toolbar angle capsule and `PromptConfigPopover` (Radix Popover, preset pills, custom angle, depth and emphasis). Create-guide API now accepts `prompt_depth` and `prompt_emphasis`, stores them on the guide, and injects them into segmentation and card prompts. Regenerate reuses the stored controls.
- **Why:** Prompt angle lived in a modal and could not steer granularity or emphasis. The capsule keeps the active lens visible in the reading toolbar.
- **Where:** `frontend/src/components/PromptConfigPopover.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/pages/BookView.js`, `frontend/src/utils/offlineBookCache.js`, `backend/models/reading_guide.py`, `backend/api/books.py`, `backend/db/mongodb.py`, `backend/services/llm_service.py`, `docs/architecture.md`, `tests/test_knowledge_mapping.py`
- **Notes:** Omitted or `standard` depth leaves the existing high-granularity prompts unchanged. Compact asks for 4–6 pillars. `high_fidelity` reinforces a detailed list and does not cap pillars at 8–12, so it does not fight the knowledge-mapping substance gates. Verified `_prompt_controls_block` and create-body validation in the backend container on 2026-10-01, then reloaded frontend and backend with `./reload_dev.sh`.

## 2026-09-30 — UI overhaul Phase 1: Radix Themes foundation & reading typography

- **What:** Installed `@radix-ui/themes` and `@radix-ui/react-icons`. Wrapped `<App>` with `<Theme>` providing dynamic appearance (`light` / `dark` / `sepia` interop), slate/blue palette, and compact 95% density. Added Radix Themes token interop in `theme.css`. Standardized long-form reading typography in BookView (`fontSize=18px`, `lineHeight=1.7`, `max-width: 72ch` measure for optimal reading scannability), while maintaining utilitarian compact typography (13-14px) for side/utility panes (`ReadingGuidePane`, `NotePane`).
- **Why:** Establish a robust design system foundation for upcoming compact prompt configuration and modern split-pane UI overhaul without CSS or token conflicts.
- **Where:** `frontend/package.json`, `frontend/src/index.js`, `frontend/src/App.js`, `frontend/src/theme.css`, `frontend/src/index.css`, `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`, `frontend/src/components/BookPane.js`, `frontend/src/components/ReadingGuidePane.css`, `.cursor-task.ui-overhaul-phase1.md`
- **Notes:** Full frontend build passes cleanly.

## 2026-09-14 — Reading guide Option A (Signpost / Read along / Carry forward)

- **What:** Refactored Mentor Pass prompts and UI so card body is orientation + read-along + residue: Signpost (`purpose`), Read along (`thought_process`, primary), Carry forward (`takeaway`, ≤3 sentences). Stopped generating `reading_summary` / `reading_bullets` (fields kept for API compat; hidden in UI). Softened “standalone knowledge unit” pressure; full substance stays in Author Shortcut / Outsider Guide. Rebuilt card-chat context around the three fields. Preserved Author Shortcut / Outsider Guide token-budget hotfix (thinking_budget=0, higher max_output_tokens, MAX_TOKENS retry).
- **Why:** Card body was competing as a third summary; Option A makes each always-visible block one job and demotes takeaway to residue.
- **Where:** `backend/services/llm_service.py`, `backend/models/reading_guide.py`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`, `docs/knowledge_mapping.md`, `.cursor-task.reading-guide-option-a.md`
- **Notes:** Regenerate a guide to pick up new card shape. Pre–Option A saved guides still load; legacy summary/bullets are hidden. No DB migration.

<!-- New entries go below this comment, newest first. -->

## 2026-09-05 — Reading guide prompts: articulation + full-scope cards

- **What:** Redesigned whole-book roadmap generation prompts (Pass 1 segmentation + Pass 2 card fill) so cards stay highly granular and knowledge-complete as a book surrogate, while preserving the author's tone, vocabulary, and craft of articulation. Extended the same stance to page-level structured guides, per-card chat, Author Shortcut, Outsider Guide, and custom-angle framing. Raised card JSON `max_output_tokens` to 5120 for denser takeaways.
- **Why:** Generic mentor summaries were flattening authorial art; readers still need detailed cards they can consume instead of the full book, and want to learn how the author articulates ideas.
- **Where:** `backend/services/llm_service.py`
- **Notes:** Schema/UI unchanged (`ReadingGuideItem` / `ReadingGuidePane`). Regenerate an existing guide to pick up the new prompts.

## 2026-07-02 — Reading guide empty state: fix misplaced actions

- **What:** Right-aligned the ⋯ overflow trigger in the guide toolbar (`margin-left: auto`). Replaced the text-only empty roadmap message with a centered empty state: primary **Generate roadmap** button, optional **New guide…**, and a short hint for overflow actions.
- **Why:** After the compact toolbar refactor, the overflow control sat on the left when no progress row was shown (no roadmap), and the main generate action was only reachable via ⋯.
- **Where:** `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-06-18 — Book list fixed width

- **What:** `Available Books` panel keeps a stable width (`min(900px, 100%)`) instead of shrinking when a page has short titles or few items.
- **Why:** Inside the flex `app-content-shell`, `max-width` alone let the block size to its content on paginated pages.
- **Where:** `frontend/src/index.css` (`.book-list-container`, list item width rules)

## 2026-06-18 — Service worker cache versioning and storage migrations

- **What:** Versioned production service worker cache per deploy (`REACT_APP_BUILD_ID` / git SHA). Shell assets (`/`, `index.html`, manifest, favicon) use **network-first**; hashed `/static/*` stays cache-first. SW update triggers a one-time auto-reload. Added `storageMigrations.js` (schema v1) with deploy-id tracking and SW reload guard reset. Synced `index.html` theme boot script with sepia + `.dark` class. Centralized remaining `authToken` reads through `getStoredAuthToken()`.
- **Why:** Stale `reading-pal-shell-v1` cache served old JS after deploys; new features (e.g. theme toggle) appeared briefly after OAuth login then reverted on refresh.
- **Where:** `frontend/public/sw.js`, `frontend/scripts/sw.template.js`, `frontend/scripts/inject-sw-build-id.js`, `frontend/src/index.js`, `frontend/src/utils/storageMigrations.js`, `frontend/src/utils/storage.js`, `frontend/public/index.html`, `frontend/Dockerfile`, `docker-compose.yml`, `deploy.sh`
- **Notes:** `npm run prebuild` injects build id into `sw.js` and `.env.production.local`. `deploy.sh` sets `REACT_APP_BUILD_ID` from git SHA. User prefs (theme, reading position, auth) are preserved across deploys.

## 2026-06-04 — Removed Regenerate roadmap from guide overflow menu

- **What:** The ⋯ menu no longer shows Regenerate roadmap when a roadmap already has cards; **Generate roadmap** appears only when there are no roadmap items yet. Empty-state copy points to ⋯ or **New guide…**.
- **Why:** Regeneration was unused; new guides already create a roadmap via **New guide…**.
- **Where:** `frontend/src/components/ReadingGuidePane.js`

## 2026-06-04 — Compact reading guide toolbar (overflow menu)

- **What:** Replaced the tall multi-row guide actions strip with a two-row compact toolbar: guide select + overflow menu (New guide, Delete, Regenerate/Generate, Generate all…); inline progress on one line. Removed duplicate reading-angle hint and standalone action buttons from the main bar.
- **Why:** Multi-guide controls wrapped on narrow panes (~148px toolbar height), wasting vertical space above roadmap cards.
- **Where:** `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-06-04 — Reading guide: collapse completed roadmap cards

- **What:** Checked roadmap items now hide signpost, reading notes, actions, chat, graphs, and child sections—only the checkbox and title remain visible. Unchecking restores full content.
- **Why:** Completed sections cluttered the guide; users wanted a compact progress view.
- **Where:** `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-06-04 — Multi reading guides and per-card LLM chat

- **What:** Readers can create up to **5** whole-book reading guides per title, each with an optional **custom reading angle** woven into the existing Architect + mentor generation prompts. Added **per-card chat** (persisted history, clear history) using the guide Gemini model. Legacy `/reading-guide` routes remain as aliases for the default guide.
- **Why:** Different study goals need different roadmap lenses; readers wanted to discuss a section in context without leaving the roadmap card.
- **Where:** `backend/models/reading_guide.py`, `backend/db/mongodb.py`, `backend/api/books.py`, `backend/services/llm_service.py`, `frontend/src/pages/BookView.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/utils/offlineBookCache.js`, `frontend/src/utils/outboxSync.js`, `docs/architecture.md`
- **Notes:** Chat is online-only. Regenerating a guide clears all card chats for that `guide_id`. IndexedDB guide cache stores `guides[]` + `activeGuideId`; outbox progress includes `guide_id`.

## 2026-06-03 — Readable dark theme and sepia comfort mode

- **What:** Refreshed dark mode using **@radix-ui/colors** (slate + blue scales with `.dark` on `<html>`). Added **sepia** as a third fixed theme (Kindle-style warm paper). Fixed surfaces that incorrectly used `--color-on-accent` as backgrounds (white panels in dark mode). Added `--color-highlight-*` tokens for note/search highlights. Theme toggle cycles **light → dark → sepia** when pinned; **Auto** restores system preference.
- **Why:** Dark UI looked harsh (neon blues, flat grays, inverted white panels). Long reading benefits from industry palettes and an optional sepia mode.
- **Where:** `frontend/src/theme.css`, `frontend/src/utils/theme.js`, `frontend/src/utils/storage.js`, `frontend/src/App.js`, `frontend/src/components/ThemeToggle.js`, `frontend/package.json`; `ReadingGuidePane.css`, `BookView.css`, `BookView.js`, `BookList.js`, `PdfUploadForm.js`, `UserManagementPage.css`, `textLinking.js`, `index.css`
- **Notes:** Persisted override key unchanged (`readingPalThemeOverride`); new value `sepia`. Book pane uses `--font-reading` (Georgia stack). No backend changes.

## 2026-05-31 — Book list cancel, duplicate upload guard, title wrap

- **What:** Enabled **Cancel** for `pending`/`processing` books (DELETE API); delete returns **404** when DB delete fails (no silent 204). Upload rejects duplicate titles per user via `sanitized_title` check before pdf_service (**409**). Fixed long titles not wrapping (scoped CSS to status badge). Offline list snapshot updated on delete (`removeBookFromListSnapshot`). Status polling reads current books from a ref after cancel.
- **Why:** Processing delete was disabled in UI; failed deletes and stale IndexedDB snapshots could restore rows. Two uploads with the same title share `{sanitized_title}.md` on disk — deleting one book removed the file for both. Title `span` inherited `white-space: nowrap` from overly broad list CSS.
- **Where:** `frontend/src/pages/BookList.js`, `frontend/src/index.css`, `frontend/src/utils/offlineBookCache.js`, `backend/api/books.py`, `backend/db/mongodb.py`
- **Notes:** pdf_service still has no cooperative job cancel; conversion may finish in background after cancel. Re-upload same title allowed after delete or when only a `failed` row exists.

## 2026-05-31 — Non-blocking MinerU jobs (fix upload timeout vs processing)

- **What:** Moved document extraction (MinerU/Paddle) off the FastAPI event loop via a dedicated thread-pool worker in `pdf_service/app.py`. Backend pdf_client gets connect/read timeouts; frontend upload timeout raised to 10 minutes for job initiation only. Host pdf start script waits for HTTP readiness on port 8502.
- **Why:** MinerU blocked the single uvicorn worker so `/process-pdf` could not return `job_id` while a prior 184-page job ran; frontend 60s timeout fired before pending/processing flow completed.
- **Where:** `pdf_service/app.py`, `backend/services/pdf_client.py`, `frontend/src/components/PdfUploadForm.js`, `scripts/pdf_service_host.sh`

## 2026-05-31 — MinerU host setup + pdf_service_host.sh env load fix

- **What:** Installed `mineru[pipeline]` in MinerU conda env; fixed `scripts/pdf_service_host.sh` to `load_env` before reading `MINERU_PYTHON`; started host pdf_service on port 8502 (Docker `pdf_service` container stopped).
- **Why:** User cleanup freed disk; MinerU import was failing and host start script did not source `.env` before resolving Python path.
- **Where:** MinerU conda env, `scripts/pdf_service_host.sh`, `.run/pdf_service.log`

## 2026-05-30 — Deploy scripts: host MinerU pdf_service vs Docker Paddle

- **What:** Added `scripts/pdf_service_host.sh` and updated `deploy.sh`, `start_services.sh`, `redeploy_app.sh` to skip Compose `pdf_service` when `PDF_SERVICE_RUNTIME=host` (default for `PDF_EXTRACTION_BACKEND=mineru`). Host worker uses `MINERU_PYTHON` from `.env`; logs under `.run/pdf_service.log`.
- **Why:** MinerU runs in host conda, not the default Docker image; deploy had always built/started the wrong pdf_service container.
- **Where:** `scripts/pdf_service_host.sh`, `deploy.sh`, `start_services.sh`, `redeploy_app.sh`, `.env`, `docs/operations.md`

## 2026-05-30 — Paddle cu118 wheel for Tesla M40 GPU

- **What:** Switched `pdf_service` Docker image from `paddlepaddle-gpu` cu126 to **cu118**. Updated `paddle_device.py` so Maxwell GPUs use GPU when the cu118 wheel is installed. Documented `PDF_OCR_DEVICE` / `PDF_LAYOUT_DEVICE=gpu:0` in operations.
- **Why:** Tesla M40 segfaults with CUDA 12 Paddle wheels; cu118 GPU inference verified (`predict OK` on gpu:0).
- **Where:** `pdf_service/Dockerfile`, `pdf_service/parsers/paddle_device.py`, `docs/operations.md`

## 2026-05-30 — Paddle layout CPU fallback on Maxwell GPUs (Tesla M40)

- **What:** Added `pdf_service/parsers/paddle_device.py` to auto-select CPU for Paddle inference on GPUs with compute capability &lt; 6.0 (Maxwell/Kepler) when `PDF_LAYOUT_DEVICE` / `PDF_OCR_DEVICE` are unset. Warn when `PDF_SCAN_FIGURE_ENGINE=mineru` (use `PDF_EXTRACTION_BACKEND=mineru` instead).
- **Why:** `LayoutDetection` on Tesla M40 initialized on GPU but segfaulted in cuBLAS during `predict()` with PaddlePaddle 3.0 + CUDA 12.
- **Where:** `pdf_service/parsers/paddle_device.py`, `pdf_service/parsers/scanned_figure_extraction.py`, `pdf_service/app.py`, `docs/operations.md`
- **Notes:** Override with `PDF_LAYOUT_DEVICE=gpu:0` at your own risk. For MinerU full parse, set `PDF_EXTRACTION_BACKEND=mineru` (not in default Docker image).

## 2026-05-30 — Scanned PDF routing fix + optional MinerU backend

- **What:** Fixed mis-routing of OCR'd scan PDFs that have a text layer but full-page embedded rasters (`pdf_is_image_heavy_scan`). Those now use text extraction plus layout figure crops (or MinerU when `PDF_EXTRACTION_BACKEND=mineru`). Always skip page-covering embedded backgrounds in `extract_pdf_images`. Added optional `pdf_service/parsers/mineru_extraction.py` and compose mount for `MINERU_MODELS_PATH`.
- **Why:** Logs showed `PDF has text layer` for a 184-page scan book, so layout/scan figure code never ran and 368 full-page images were saved. User expected MinerU; the running Docker image only had PaddleOCR layout, not `mineru`.
- **Where:** `pdf_service/app.py`, `pdf_service/parsers/mineru_extraction.py`, `pdf_service/parsers/scanned_figure_extraction.py`, `docker-compose.yml`, `docs/operations.md`
- **Notes:** For MinerU: set `PDF_EXTRACTION_BACKEND=mineru` in `.env` and run pdf_service where `mineru[pipeline]` is installed (e.g. `start_services.sh` MinerU conda), or add MinerU to the Docker image. Rebuild/restart `pdf_service` after pulling this change.

## 2026-05-28 — Scanned PDF layout figure extraction (Phase 2)

- **What:** Added PaddleOCR `LayoutDetection` (PP-DocLayout) for scanned-page figure extraction in `pdf_service/parsers/scanned_figure_extraction.py`. Scanned PDFs now detect `image`/`figure`/`chart` regions inside flat page bitmaps, crop them to `/images/app/*_fig*.png`, and skip page-covering embedded backgrounds. Engine is configurable via `PDF_SCAN_FIGURE_ENGINE` (`layout` default, `heuristic` fallback, or `both`).
- **Why:** Figures in scan-based PDFs live inside the page photo, not as separate PDF image objects; naive `page.get_images()` exported the whole scanned page as one image.
- **Where:** `pdf_service/parsers/scanned_figure_extraction.py`, `pdf_service/app.py`, `pdf_service/Dockerfile`, `docs/operations.md`
- **Notes:** First run downloads layout weights. Tune with `PDF_LAYOUT_MODEL_NAME`, `PDF_LAYOUT_FIGURE_SCORE_THRESHOLD`, and area-ratio bounds. Set `PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True` in Docker to avoid startup host checks.

## 2026-05-12 — Reading Guide: tighter roadmap spacing and Safari actions overflow

- **What:** Removed duplicate nested `.reading-guide-actions` when `hideHeader` (merged-nav) was true so padding/flex width is not doubled. Capped progress bar fill width at 100% when completed count exceeds total. Tightened roadmap card / inner content padding and left indents; added progress bar styles, `min-width: 0` / `flex: 1 1 0%` on action buttons, and safe-area horizontal padding for embed actions.
- **Why:** Safari horizontal overflow and an overly wide actions strip were largely from nested flex containers plus an uncapped 129% progress fill; roadmap cards felt heavy on padding/margin.
- **Where:** `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-05-09 — Added targeted redeploy helper for faster update rollout

- **What:** Added `redeploy_app.sh`, a lightweight redeploy script that rebuilds/restarts only affected Docker Compose services instead of full stack teardown/recreate. Change detection now considers both current working-tree edits and latest commit diff (`HEAD~1..HEAD`) by default, with optional custom ref range flags.
- **Why:** Development and post-pull refresh workflows needed a faster path than `deploy.sh` while still reliably applying newly developed fixes/features to running services.
- **Where:** `redeploy_app.sh`, `README.md`, `docs/operations.md`
- **Notes:** `deploy.sh` remains the clean rebuild path; use `redeploy_app.sh` for normal incremental redeploy.

## 2026-05-08 — Relaxed Roadmap Filtering & Granularity

- **What:** Significantly relaxed "Substance Gate" and "Thin Segment" thresholds and adjusted Architect prompt to increase roadmap granularity.
    - Reduced `content_len` filter from 40 to 20 chars in `KnowledgeMapper`.
    - Reduced `segment_word_count` skip threshold from 10 to 5 words in `LLMService`.
    - Expanded `STRUCTURAL_KEYWORDS` to include "Secret", "Story", "Lesson", "Step", "Law", "Principle", "Rule".
    - Updated Architect prompt to aim for 10-15 pillars for a book and treat headings as primary signals for boundaries.
- **Why:** Previous thresholds were too aggressive, causing whole books (like "The One Minute Manager") to generate only 4-6 cards.
- **Where:** `backend/services/knowledge_mapper.py`, `backend/services/llm_service.py`
- **Notes:** Balanced to reduce layout noise while preserving narrative detail.

## 2026-05-08 — Book pane flex chain: internal scroll vs 9000px-tall body

- **What:** Fixed the flex/min-height chain so `.book-pane-body` stays viewport-bounded and scrolls internally (`flex: 1 1 0%`, `min-height: 0` / `min-width: 0` on `main-content-area`, `book-pane-area`, `book-pane-wrapper`, `book-pane-container`, and `book-pane-body`). Removed `height: 100%` + `flexShrink: 0` on `book-pane-area` that let the pane grow to full content height (~9000px) so `scrollTop` on the scroller stayed useless and the scroll-to-top FAB never appeared.
- **Why:** User devtools showed `.book-pane-body` with height equal to full page text; the floating button tracks scroll containers—if the “scroller” is the document or the element never gets a bounded height, the control stays hidden and reading feels broken.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`

## 2026-05-08 — App shell height + window scroll for scroll-to-top FAB

- **What:** Gave authenticated routes a flex column shell (`html`/`body`/`#root` height chain, `.App` + `.app-content-shell`, NavBar `flex-shrink: 0`) so Book View fills the area below the NavBar instead of using `height: 100vh` on the book root (which stacked under the bar and caused document scrolling). Removed duplicate `100vh` `.book-view-container` rule from `index.css`, set `.book-view-container` to `height: 100%` + flex growth in `BookView.css`, and wired the FAB to `window` scroll/resize plus `window.scrollTo` on click. FAB `z-index` raised so it stays above incidental overlays.
- **Why:** Users were scrolling the **window** while inner pane `scrollTop` stayed 0, so the FAB never met its visibility condition and appeared “missing” in both guide and original modes.
- **Where:** `frontend/src/index.css`, `frontend/src/App.js`, `frontend/src/components/NavBar.css`, `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`

## 2026-05-08 — Scroll-to-top FAB visibility and scroll-source unification

- **What:** Unified Book View scroll-source handling so the floating scroll-to-top button uses effective scroll state across both outer (`.book-pane-body`) and guide inner (`.reading-guide-content`) containers. Simplified reveal behavior to a predictable low threshold and updated scroll-dependent flows (initial restore, debounced reading-position save, bookmark save/jump) to use the same active container logic by mode.
- **Why:** The button could remain hidden when users were scrolling a different active container than the one being measured, especially in guide/original transitions and low-overflow scenarios.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-05-08 — Book view floating scroll-to-top button

- **What:** Added a floating scroll-to-top button in Book View that appears after the user scrolls down in either Guide or Original mode, scrolls the active pane back to the top, and repositions when the Back-to-Guide floating button is visible.
- **Why:** Readers need a quick, always-visible way to return to the top without manually dragging through long content pages.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`, `frontend/src/components/ReadingGuidePane.css`
- **Notes:** Portals to `document.body`, `useLayoutEffect` + retries + `ResizeObserver`. **Bugfix:** Guide mode had been listening only on `.reading-guide-content`, but without `min-height: 0` the flex child grew with content so the **outer** `.book-pane-body` actually scrolled and the inner ref never moved—visibility now considers both scrollers; `.reading-guide-content` gets `min-height: 0` so inner scrolling works as intended.

## 2026-05-07 — Multi-Layer Fragment Filtering & Documentation

- **What:** Implemented a four-layer filtering strategy (Hard Heuristics, Metadata Skip-List, LLM Architectural Discard, and Mentor Hallucination Guard) and documented the logic.
- **Why:** To eliminate "bad" titles (single words like "The", "One") and prevent LLM hallucination of deep meaning for non-substantive layout fragments in poorly parsed PDFs.
- **Where:** `backend/services/knowledge_mapper.py`, `backend/services/llm_service.py`, `docs/knowledge_mapping.md`

## 2026-05-07 — Roadmap UI surfaces knowledge hubs and signposts

- **What:** Updated roadmap cards to display `purpose` as a signpost under the title and show a `Knowledge Hub` badge when `hub_score` is positive. Refined card spacing and badge/signpost styling, and avoided duplicate takeaway rendering when it matches the signpost.
- **Why:** Knowledge Mapping now emits hub scores and signpost purpose text, and readers need those fields visible in the roadmap hierarchy.
- **Where:** `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-05-05 — Deploy detached run no longer auto-shuts down

- **What:** Updated `deploy.sh` to stop trapping `EXIT` for cleanup and only trap `SIGINT`/`SIGTERM`, so the final `docker compose up --force-recreate -d` keeps containers running after successful script completion.
- **Why:** Detached mode was immediately undone because normal script exit triggered `cleanup()`, which called `docker compose down`.
- **Where:** `deploy.sh`

## 2026-05-04 — Added Outsider Guide generation per roadmap card

- **What:** Added a new roadmap-card action and expandable section named `Outsider Guide`, including backend generation endpoint (`POST /api/books/{book_id}/reading-guide/cards/{card_id}/outsider-guide`), roadmap persistence fields (`outsider_guide`, `outsider_source_word_count`, `outsider_word_count`), and frontend state/UI wiring to generate and display the content alongside Author Shortcut.
- **Why:** Readers who are new to a topic need a guided, easier-entry rewrite that still keeps the original author’s style, distinct from the shorter Author Shortcut compression goal.
- **Where:** `backend/services/llm_service.py`, `backend/api/books.py`, `backend/models/reading_guide.py`, `frontend/src/pages/BookView.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-05-04 — Timestamp-based offline/online reconciliation

- **What:** Added timestamp-aware reconnect reconciliation so cached notes/bookmarks merge with server state by `updated_at || created_at` instead of blindly overwriting local snapshots. Outbox bookmark creates now remap local IDs to server IDs and keep canonical server timestamps after replay. Guide progress cache now stores local touch metadata and reconciles with server progress on refresh.
- **Why:** Reconnect flows could overwrite newer offline state with stale server snapshots and could leave temporary local/server duplicates for bookmarks after delayed outbox replay.
- **Where:** `frontend/src/utils/syncReconciler.js`, `frontend/src/pages/BookView.js`, `frontend/src/utils/outboxSync.js`, `frontend/src/utils/offlineBookCache.js`, `backend/db/mongodb.py`
- **Notes:** Backend note inserts now always set `created_at` and `updated_at` defaults so frontend/server comparisons are stable.

## 2026-05-04 — Explicit pagination now always resets to page start

- **What:** Hardened explicit pagination in Book View to clear stale initial-scroll restore state and force top-of-page landing for target pages in both Original and Guide modes, while zeroing per-page cached scroll for the target page.
- **Why:** `Previous`/`Next` and direct page jumps could still reopen the destination page at an old offset due to competing restore state, so readers did not reliably land at the beginning of the new page.
- **Where:** `frontend/src/pages/BookView.js`

## 2026-05-04 — Deploy volume purge changed to opt-in

- **What:** Made `deploy.sh` preserve Docker volumes by default, and added `--purge-volumes` to explicitly enable destructive volume removal. The script now uses non-volume `docker compose down` and `docker system prune` unless this flag is provided.
- **Why:** Default-safe deploy behavior avoids accidental data loss for useful stopped-container or named-volume data while still allowing full cleanup on demand.
- **Where:** `deploy.sh`

## 2026-05-04 — Deploy script now purges unused Docker storage

- **What:** Expanded `deploy.sh` cleanup to run a full unused Docker storage purge (`docker system prune -af --volumes`) plus builder cache prune before the no-cache rebuild.
- **Why:** The prior script only cleared builder cache, which could still leave stale unused containers/images/networks/volumes consuming space and occasionally interfering with clean deploy expectations.
- **Where:** `deploy.sh`

## 2026-05-01 — Roadmap card reference excerpt with leading context

- **What:** Reference preview (`preview_text`) now prepends up to ~140 characters of segment text immediately before the first meaningful sentence (trimmed at a prior sentence boundary when possible), optionally followed by short continuation; the card blockquote shows `preview_text` when present. `key_quote` remains sentence-only so “View in original text” highlighting still anchors on that sentence first.
- **Why:** Showing only the headline sentence felt abrupt; readers expect a brief lead-in from the passage before the anchor sentence on the roadmap card.
- **Where:** `backend/services/llm_service.py`, `frontend/src/components/ReadingGuidePane.js`

## 2026-05-01 — Next/Prev top scroll after guide jump (stale highlight scroll)

- **What:** Added `bookPaneScrollEpochRef` bumped on explicit pagination so delayed guide-highlight `scrollIntoView` timeouts cannot run after page changes; switched highlight scroll to `behavior: 'auto'`; sync `bookScrollPositionByPage` to `0` on explicit pagination and re-apply top via nested `requestAnimationFrame`. Explicit-pagination top scroll now runs even when `viewMode` is still `guide` (same scroll container).
- **Why:** Guide search used a 200ms timeout and smooth scrolling; explicit pagination cleared guards synchronously, so a stale timeout could move the pane after `scrollTop = 0`, making Next/Prev appear broken after jumping from the roadmap.
- **Where:** `frontend/src/pages/BookView.js`

## 2026-05-01 — PDF service image now bundles parser package

- **What:** Updated the `pdf_service` Docker image build to copy the `parsers/` package into `/app` so `app.py` can import `parsers.document_parsers` at startup.
- **Why:** The container was starting with `ModuleNotFoundError: No module named 'parsers'`, which kept `pdf_service` down and caused backend uploads to fail with 503/connection-refused errors.
- **Where:** `pdf_service/Dockerfile`

## 2026-05-01 — Roadmap cutoff marker and deterministic reference sentence

- **What:** Made roadmap card reference text deterministic by extracting the first meaningful sentence from each segment source excerpt, and used that sentence as the card quote/reference baseline. Added a visible inline cutoff marker in Original Text mode at the roadmap segment `end_offset` when navigating from `View in original text`.
- **Why:** Users needed a reliable, source-grounded reference sentence on every card and a clear visual indicator in-book showing where each roadmap segment ends.
- **Where:** `backend/services/llm_service.py`, `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`

## 2026-05-01 — Explicit pagination top-scroll restored after guide jumps

- **What:** Hardened explicit pagination (`Previous`/`Next`/page input) to always force original-pane top scroll on target-page render by resetting stale top-scroll page markers at pagination start and removing an over-strict `pageActuallyChanged` gate on explicit-pagination landing.
- **Why:** After navigating from Reading Guide into Original text, stale page-tracking state could prevent explicit pagination from re-applying the expected top-of-page landing behavior.
- **Where:** `frontend/src/pages/BookView.js`

## 2026-05-13 — Bulk roadmap generation: modal choice (graphs, shortcuts, outsider guides)

- **What:** Replaced the single-purpose bulk shortcut button with `Generate all…`, which opens a dialog to run sequential generation for all cards: concept graphs, author shortcuts, or outsider guides. Introduced `roadmapBulkJob` state (`graphs` | `shortcuts` | `outsiders`) so the toolbar shows progress and per-card actions disable only for the matching bulk type. Extracted `generateGraphForCard` from the former inline graph handler for reuse with bulk runs; nested roadmap cards now receive the same bulk-job prop as top-level cards.
- **Why:** Readers often want bulk coverage for graphs or outsider guides as well as shortcuts; a single entry point avoids cluttering the toolbar with three separate buttons.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-05-13 — Bulk roadmap generation: modal choice (graphs, shortcuts, outsider guides)

- **What:** Replaced the single-purpose bulk shortcut button with `Generate all…`, which opens a dialog to run sequential generation for all cards: concept graphs, author shortcuts, or outsider guides. Introduced `roadmapBulkJob` state (`graphs` | `shortcuts` | `outsiders`) so the toolbar shows progress and per-card actions disable only for the matching bulk type. Extracted `generateGraphForCard` from the former inline graph handler for reuse with bulk runs; nested roadmap cards now receive the same bulk-job prop as top-level cards.
- **Why:** Readers often want bulk coverage for graphs or outsider guides as well as shortcuts; one entry point avoids cluttering the toolbar with three separate buttons.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-05-01 — Added bulk Author Shortcut generation button

- **What:** Added a `Generate All Shortcuts` action in the roadmap panel that iterates all roadmap cards and triggers Author Shortcut generation sequentially. Shared the single-card update path so word counts and shortcut text are persisted in roadmap state/cached guide consistently; disabled per-card shortcut buttons while bulk generation is running.
- **Why:** Generating shortcuts one card at a time is slow and repetitive for large roadmaps; bulk generation makes the workflow practical for full-book coverage.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-04-30 — Author Shortcut panel shows source/output word counts

- **What:** Added `alternative_source_word_count` and `alternative_word_count` to roadmap items, computed and returned these counts from the Author Shortcut generation endpoint, and surfaced them in the expanded Author Shortcut details UI.
- **Why:** Readers need quick visibility into how compressed the generated shortcut is relative to its reference text.
- **Where:** `backend/api/books.py`, `backend/models/reading_guide.py`, `frontend/src/pages/BookView.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`

## 2026-04-30 — Author Shortcut now uses full source passage

- **What:** Removed the 6000-character cap in Author Shortcut generation so the LLM receives the full selected source passage from the roadmap card offsets.
- **Why:** Truncation could exclude later context from long sections and made shortcut generation depend only on the first part of the source.
- **Where:** `backend/services/llm_service.py`

## 2026-04-29 — Multi-format ebook ingestion in document worker

- **What:** Extended the `pdf_service` worker to ingest common ebook/document formats (`pdf`, `epub`, `mobi`, `azw`, `azw3`, `docx`, `txt`, `html`) using format routing plus parser helpers, with strict-fail behavior for unsupported/failed extraction and unchanged callback contract. Added parser dependencies and Calibre runtime support for MOBI/AZW conversion, widened backend/frontend upload validation and file picker support, and refreshed architecture/operations/readme guidance plus smoke coverage for non-PDF formats.
- **Why:** Upload flow was effectively PDF-only; users needed first-class ebook ingestion without fallback ambiguity and with explicit failure when extraction cannot be trusted.
- **Where:** `pdf_service/app.py`, `pdf_service/parsers/document_parsers.py`, `pdf_service/requirements.txt`, `pdf_service/Dockerfile`, `pdf_service/scripts/smoke_test_pdf_pipeline.py`, `backend/services/pdf_client.py`, `backend/api/books.py`, `frontend/src/components/PdfUploadForm.js`, `frontend/src/components/NavBar.js`, `frontend/src/pages/BookList.js`, `frontend/src/pages/BookView.js`, `README.md`, `docs/architecture.md`, `docs/operations.md`, `AGENTS.md`

## 2026-04-28 — Architecture and operations documentation refresh with targeted backend cleanup

- **What:** Rewrote the root `README.md` to reflect the current multi-service stack and added `docs/architecture.md` and `docs/operations.md` covering service boundaries, request/data flow, run modes, env vars, and deployment caveats. Added `.cursor/rules/docs-architecture-ops-sync.mdc` so future architecture/ops changes require matching doc updates. Applied quick readability/efficiency fixes by removing verbose auth-header logging in the books auth dependency, routing PDF upload calls through the shared `backend/services/pdf_client.py` helper, aligning `backend/api/llm.py` markdown path with env configuration, and removing a duplicate `get_client_ip` definition in `image_server/app.py`.
- **Why:** Current documentation had drifted from implemented behavior (networking, service roles, runtime paths), and several low-risk code cleanup opportunities were adding noise and maintenance overhead.
- **Where:** `README.md`, `docs/architecture.md`, `docs/operations.md`, `.cursor/rules/docs-architecture-ops-sync.mdc`, `backend/api/books.py`, `backend/api/llm.py`, `backend/main.py`, `image_server/app.py`

## 2026-04-28 — Paging top-scroll stabilized and offline expectations clarified

- **What:** Added explicit pagination intent handling in Book View so `Previous`/`Next` and direct page jumps clear guide-jump transient scroll state and force deterministic top-of-page landing after page commit. Also gated guide-highlight auto-scroll and guide->original restore interactions so they no longer override explicit pagination. Hardened outbox replay to continue processing after per-entry failures and aligned queued note-create headers with authenticated requests. Added offline behavior notes to README and clearer Book View messaging when no cached copy exists.
- **Why:** Page flips could land away from top due to effect races with guide-highlight/pending-scroll state, and offline behavior appeared unreliable because fallback/sync limits were not clearly surfaced.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/utils/outboxSync.js`, `README.md`

## 2026-04-28 — Medium-width toolbar overlap prevented with row reflow

- **What:** Added a medium breakpoint for the floating book toolbar header that changes layout from 3 columns to a 2-row grid (`left/right` controls on the first row, pagination on the second), and allows controlled wrapping in pagination/font controls.
- **Why:** At medium widths, toolbar sections were competing for horizontal space and visually overlapping; row reflow preserves all controls without collisions.
- **Where:** `frontend/src/pages/BookView.css`

## 2026-04-28 — Author Shortcut length target set to 30%

- **What:** Updated Author Shortcut generation guidance to target approximately 30% of the source passage length, including dynamic source and target word-count hints in the LLM prompt.
- **Why:** Shortcut output needed a more consistent compression ratio so each rewrite is clearly shorter while still retaining core claims and tone.
- **Where:** `backend/services/llm_service.py`

## 2026-04-26 — Note highlight replay anchored with generous fallback

- **What:** Improved Book View note highlight replay by resolving note ranges via anchor-window text matching (`source_text` near `global_character_offset`) with exact then whitespace-normalized matching, plus a bounded generous fallback range when exact mapping fails. Also aligned selection offset capture to the latest page boundaries via a ref to reduce stale offset fallback and softened `.note-highlight` box model so visual bars better match text spans.
- **Why:** Persisted note highlights could appear shifted after select -> add note because selection offsets are computed from rendered DOM text while replay ranges were previously reconstructed with a raw `start + length` assumption.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`

## 2026-04-26 — Floating toolbar reorganized with single view-mode switch

- **What:** Reorganized the floating book toolbar into a three-zone layout: left (`Menu`, single Guide/Original switch, `Add Bookmark`, `Add note`), center (pagination), and right (font size/line-height controls). Replaced the dual view-mode buttons with one switch-style toggle and moved `Add Bookmark`/`Add note` out of the dropdown into visible toolbar buttons.
- **Why:** The prior layout felt crowded and inconsistent with the requested control grouping; a single mode switch reduces button count and makes mode state clearer.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`

## 2026-04-26 — Pagination buttons now land at page top

- **What:** Updated Book View pagination so clicking `Previous` or `Next` always lands at the top of the destination page, even if that page had a previously cached scroll offset.
- **Why:** The per-page scroll-restore effect was reapplying old offsets after page changes, which made button navigation feel inconsistent.
- **Where:** `frontend/src/pages/BookView.js`

## 2026-04-24 — Book toolbar decoupled as floating arrow-origin panel

- **What:** Reworked the book controls toolbar into a `createPortal` fixed overlay so it is no longer part of the in-flow book pane header, and kept it floating in both expanded and retracted states. The retract/expand interaction is now a single right-edge arrow button with an animated panel that expands and collapses from the arrow outward right-to-left.
- **Why:** The prior implementation still behaved like a header-associated control block and used a separate collapsed callout; the requested UX is a consistently floating control with a unified arrow-driven reveal animation.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`

## 2026-04-23 — PDF pipeline formatting/image reliability hardening

- **What:** Aligned PDF service callback payload with backend expectations by including `images` metadata; added backend fallback extraction of image filenames from markdown for legacy callbacks; fixed page merge separator handling to rejoin with canonical `---`; switched markdown image injection to stable `/images/app/<filename>` links; hardened temp upload naming with job-scoped filenames; parameterized compose callback URL with `BACKEND_PORT`; expanded smoke checks for image-link and separator invariants; and made PaddleOCR import optional at startup so text/image flows do not crash when OCR deps are absent.
- **Why:** PDF jobs could complete with poor markdown segmentation and missing image metadata/links due to callback and separator issues, while environment-specific OCR imports could fail the whole worker even for non-OCR paths.
- **Where:** `pdf_service/app.py`, `backend/api/books.py`, `pdf_service/scripts/smoke_test_pdf_pipeline.py`, `docker-compose.yml`

## 2026-04-23 — Book View Menu dropdown as fixed overlay

- **What:** Render the Book View “Menu” dropdown with `createPortal` to `document.body`, position it with `position: fixed` from the menu button’s `getBoundingClientRect()`, and refresh on window resize, capture-phase scroll, and book pane frame updates. Click-outside now treats the portaled menu as inside the control.
- **Why:** The in-flow `position: absolute` panel expanded layout and pushed content; overlaying avoids reflow and matches floating-toolbar UX.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`

## 2026-04-22 — Alternative Reading reframed as Author Shortcut

- **What:** Updated the roadmap rewrite prompt to generate a concise passage in the original author's perspective (not editor voice), and renamed visible UI copy from `Alternative Reading` to `Author Shortcut` in the card button/section title and offline error message.
- **Why:** The intended experience is shortcut reading that still feels like the author speaking, rather than edited commentary.
- **Where:** `backend/services/llm_service.py`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/pages/BookView.js`

## 2026-04-22 — Fast targeted reload script for continuous dev

- **What:** Added `reload_dev.sh`, a lightweight reload helper that targets only affected Docker services instead of full teardown/prune rebuilds. It supports auto-detection from `git status`, explicit `--service` selection, `--all`, `--no-build`, `--with-deps`, and `--dry-run`.
- **Why:** Existing refresh/deploy flow is optimized for clean deployments, but too slow during active iteration because it performs `docker compose down` and image pruning before rebuilding everything.
- **Where:** `reload_dev.sh`, `README.md`
- **Notes:** Default path reloads `backend` + `frontend` when no mapped changes are found.

## 2026-04-22 — Roadmap card Alternative Reading generation

- **What:** Replaced roadmap card `Thought process` display with an `Alternative Reading` section and added an on-demand `Alternative Reading` button per card. Added backend endpoint `POST /api/books/{book_id}/reading-guide/cards/{card_id}/alternative-reading` that reads the card source excerpt, asks the guide LLM for a shorter author-style rewrite, persists it to the roadmap item, and returns it to the UI.
- **Why:** Readers need a faster, easier-to-consume version of referenced content while keeping the original idea and tone. On-demand generation avoids extra roadmap-generation cost and only runs when requested.
- **Where:** `backend/api/books.py`, `backend/services/llm_service.py`, `backend/models/reading_guide.py`, `frontend/src/pages/BookView.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/src/components/ReadingGuidePane.css`
- **Notes:** `alternative_reading` is optional and backward-compatible for existing guides.

## 2026-04-21 — BookView toolbar retract/expand and guide return-to-card

- **What:** Book pane controls use a sticky wrapper with a **▼ / ▲ toggle** that hides/shows the **entire toolbar** (not a compact subset), with optional **sessionStorage** persistence. When hidden, a fixed **Show bar** callout remains available so users can restore the toolbar from anywhere while scrolling. The toolbar lives **inside** `.book-pane-container` so `position: sticky` pins it while the book body scrolls; content sits in `.book-pane-body` with padding. Reading Guide **View in original text** now sends `sourceItemId`; returning via **Back to Reading Guide** expands roadmap ancestors as needed, scrolls the source card into view, then clears the focus id. Roadmap cards expose `data-roadmap-item-id` for targeting.
- **Why:** Narrow headers wrapped messily; users wanted the same retract/expand everywhere. Scroll-only restore did not reliably return to nested cards after remount.
- **Where:** `frontend/src/pages/BookView.js`, `frontend/src/pages/BookView.css`, `frontend/src/components/ReadingGuidePane.js`
- **Notes:** Guide vertical scroll restore still applies only when saved `scrollTop > 0` (unchanged from prior behavior).

## 2026-03-25 — Cross-route offline: book list + upload

- **What:** IndexedDB (`readingPalOffline` v2) gains `bookListSnapshot` for the last successful paginated `/api/books/` response; `getBookSummariesFromMeta()` lists books with cached `meta`. BookList persists on success, rehydrates from snapshot plus meta on network/offline failure, shows a banner, and disables rename/delete/pagination while offline or when showing cache. PdfUploadForm listens for `online`/`offline`, disables inputs and blocks upload without a connection.
- **Why:** Navigating BookView → book list remounted BookList and cleared state; offline fetch left an empty list and a full-page error. Upload offline was confusing without gating.
- **Where:** `frontend/src/utils/offlineBookCache.js`, `frontend/src/pages/BookList.js`, `frontend/src/components/PdfUploadForm.js`
- **Notes:** Existing users get DB upgrade on next open (v1→v2). Pagination while offline is intentionally disabled; coming back online refetches via the `online` event.

## 2026-03-23 — Backend Python corrected to 3.10 for Motor 2.x

- **What:** Corrected backend base image from Python 3.11 to Python 3.10 while keeping `motor<3.0`.
- **Why:** Container crash showed `ImportError: cannot import name 'coroutine' from 'asyncio'` from Motor 2.x on Python 3.11. Python 3.10 is required for this driver line with the current MongoDB 3.6 server.
- **Where:** `backend/Dockerfile`
- **Notes:** Rebuild backend image to apply (`docker compose build --no-cache backend && docker compose up -d backend`).

## 2026-03-23 — Backend Mongo compatibility rollback (restore login)

- **What:** Rolled backend runtime from `python:3.12-slim` to `python:3.11-slim` and reverted Mongo driver to `motor<3.0` to keep compatibility with a MongoDB server exposing wire version 6.
- **Why:** Backend was starting without a usable DB handle (`MongoDB connection failed: ... requires at least wire version 8`), causing Google OAuth callback user upsert to fail with `Could not create or update user.`.
- **Where:** `backend/Dockerfile`, `backend/requirements.txt`
- **Notes:** Rebuild and restart backend after pulling (`docker compose build backend && docker compose up -d backend`). Longer term: upgrade MongoDB to 4.2+ to move back to newer Motor/PyMongo.

## 2026-03-23 — Google login hardening after local-storage rollout

- **What:** Hardened Google OAuth user persistence to normalize/lowercase emails, match existing users case-insensitively by email before insert, and recover from duplicate-key races by refetching and updating existing user records. Updated Mongo startup health check to use `ping` instead of `ismaster`, and added `dnspython` dependency for `mongodb+srv://` URIs.
- **Why:** Production Google callback started returning `500 {"detail":"Could not create or update user."}` after recent deployment; this path was vulnerable to DB connection/URI resolver issues and duplicate/case mismatch user conflicts during create-or-link.
- **Where:** `backend/db/mongodb.py`, `backend/requirements.txt`
- **Notes:** Rebuild/redeploy backend so new dependencies are installed. If issue persists, inspect backend logs for Mongo connection errors or duplicate key details during `/api/auth/auth/google/callback`.

## 2026-03-22 — Backend: Motor upgraded for Python 3.12

- **What:** Updated backend MongoDB async driver dependency from `motor<3.0` to `motor>=3.5,<4`.
- **Why:** Backend container now runs Python 3.12; old Motor versions import `asyncio.coroutine` and crash at startup on 3.12.
- **Where:** `backend/requirements.txt`
- **Notes:** Rebuild backend image after pulling this change so the new dependency is installed (`docker compose build backend && docker compose up backend`).

## 2026-03-20 — Offline book cache, annotations outbox, service worker

- **What:** IndexedDB (`readingPalOffline`) stores per-book markdown, reading guide + progress, graph PNG blobs, markdown image blobs, and a merged bookmarks/notes mirror. Failed network loads fall back to cache; signed image URLs are prefetched into blobs. Outbox replays `create/delete` bookmark & note, and roadmap progress, when the browser goes online. Production-only `public/sw.js` caches same-origin shell assets (`/static/*`, `/`, manifest, favicon). UI banner when offline; reformat / roadmap / graph generation disabled offline; Ask LLM disabled in `NotePane` offline; plain notes still save locally and sync later.
- **Why:** Reading guides and graphs use short-lived signed URLs; users need cached text, guide, and figures plus working bookmarks/notes/jumps without the API, then sync when back online.
- **Where:** `frontend/src/utils/offlineBookCache.js`, `frontend/src/utils/outboxSync.js`, `frontend/src/pages/BookView.js`, `frontend/src/components/NotePane.js`, `frontend/src/components/ReadingGuidePane.js`, `frontend/public/sw.js`, `frontend/src/index.js`.
- **Notes:** First offline visit with empty HTTP cache still needs one prior online load for the bundle. JWT remains in `localStorage`; login still requires network.

## 2026-03-20 — Backend: Python 3.12 + google-genai SDK

- **What:** Backend Docker image uses Python 3.12. Replaced deprecated `google-generativeai` with the GA **`google-genai`** SDK (`from google import genai`, `client.aio.models.generate_content` for async). PDF service requirements/Dockerfile updated the same way; `reformat_markdown_with_gemini` uses `genai.Client` + `models.generate_content`.
- **Why:** Eliminate startup `FutureWarning`s from EOL Python 3.9 and end-of-life `google.generativeai` package.
- **Where:** `backend/Dockerfile`, `backend/requirements.txt`, `backend/services/llm_service.py`; `pdf_service/requirements.txt`, `pdf_service/Dockerfile`, `pdf_service/app.py`.
- **Notes:** Guide/whole-book JSON paths use `types.GenerateContentConfig(system_instruction=..., max_output_tokens=...)`. Fixed misplaced `else` that logged “unknown LLM_SERVICE” when the guide LLM was not Gemini.

## 2026-03-20 — Notes: allow empty body

- **What:** Saving a note no longer requires non-empty text; whitespace-only input is stored as an empty string.
- **Why:** Users wanted to add a placeholder or location-only note without typing body text.
- **Where:** `frontend/src/components/NotePane.js`

## 2026-03-20 — BookView: shorter virtual pages

- **What:** Reduced `APPROX_CHARS_PER_PAGE` from 25000 to 8000 so each in-book page shows less markdown and total page count increases (same splitting logic in `calculatePageBoundaries`). Kept book list at 10 books per page. Synced `APPROX_CHARS_PER_PAGE_FOR_GUIDE` in the backend so reading-guide page boundaries match the UI.
- **Why:** Reading view felt like too much content per page; book list pagination stays at 10 books per page.
- **Where:** `frontend/src/pages/BookView.js`, `backend/api/books.py`

## 2026-03-20 — Book list total count (X-Total-Count)

- **What:** `GET /api/books/` now honors `skip`/`limit`, counts matching documents, and sets `X-Total-Count`. Added `count_books()` in MongoDB layer. CORS exposes `X-Total-Count` for cross-origin clients.
- **Why:** The book list UI read `X-Total-Count` and showed “Total: 0 books” because the backend never sent the header; pagination query params were ignored.
- **Where:** `backend/db/mongodb.py`, `backend/api/books.py` (`list_books`), `backend/main.py` (CORS `expose_headers`).
- **Notes:** Default `limit` remains 100 when query params are omitted (backward compatible).

## 2026-05-23 — EPUB upload stuck on last Gemini reformat chunk

- **What:** `pdf_service` Gemini reformat now uses `GenerateContentConfig` with `AutomaticFunctionCallingConfig(disable=True)`, per-chunk HTTP timeout (`PDF_GEMINI_REFORMAT_TIMEOUT_MS`, default 360000 ms), and `system_instruction` instead of a huge inline prompt. Timeouts/errors fall back to the original chunk so the pipeline can finish. Blocking reformat runs in `asyncio.to_thread`; callback POST timeout raised to 60s. Upload sets book status to `processing` when a `job_id` is returned.
- **Why:** Large EPUBs (e.g. ~600k chars → 15 chunks) could hang forever on the final `generate_content` call (no HTTP timeout, AFC enabled); UI stayed on “processing” with no callback.
- **Where:** `pdf_service/app.py`, `backend/api/books.py`.
- **Notes:** Tune `PDF_GEMINI_REFORMAT_TIMEOUT_MS` if chunks legitimately exceed 6 minutes. Restart `pdf_service` after deploy; re-upload books that were stuck mid-job.

## 2026-05-07 — Knowledge mapping backbone for whole-book roadmap

- **What:** Refactored `knowledge_mapper.py` into a `KnowledgeMapper` class with structured heading-tree extraction, reference mapping, `hub_score` computation, and conversion to `ReadingGuideItem`. Added `ReadingGuideItem.hub_score` and `ReadingGuideItem.purpose`. Added `LLMService.generate_roadmap()` to build roadmap items from the mapper and optionally fill missing node purposes via guide Gemini JSON output.
- **Why:** Whole-book roadmap generation needed a deterministic hierarchical semantic backbone from markdown structure while retaining LLM enrichment for signposts.
- **Where:** `backend/services/knowledge_mapper.py`, `backend/models/reading_guide.py`, `backend/services/llm_service.py`, `backend/api/books.py`, `tests/test_knowledge_mapping.py`.
- **Notes:** Whole-book API route now prefers `generate_roadmap()` and keeps deterministic fallback logic. Added tests for hierarchy, hub scoring, and roadmap-item presence in API response payload.
