# TypeScript: Vitest, Testing Library, fast-check, and Playwright

Checked on 2026-12-04 against the current documentation of each tool, and by runs on Vitest 5.1.0 and jsdom 31.0.1. When an API fails, read the current documentation.

## Running the smallest set (Vitest)

`<vitest command>` is the project's call of Vitest without a subcommand. A script that already holds `run`, as in `"test": "vitest run"`, takes only what follows `run` below: Vitest reads a second `run` as one more filter, and also runs the files whose path holds that word.

- One file: `<vitest command> run <file>`. One test: add `-t "<pattern>"`. The pattern is a regular expression, matched against the full name: the names of the enclosing `describe` blocks and of the test, joined with ` > `. Every test that matches runs.
- The tests that import given source files: `<vitest command> related --run <source files>`. By default it follows an import whose path is written out, `import('./file.js')` included, and not a path that the code computes.
- The tests that a change affects: `<vitest command> run --changed`, or `--changed <git reference>`.

## Components

Use the setup that the project has.

- **Testing Library in jsdom** (`@testing-library/react`). Find an element in the order that the documentation gives: `getByRole` with `name` first, `getByLabelText` for a form field, `getByText` for other content, and `getByTestId` only when role and text cannot match. `findBy…` waits for an element that appears later. `queryBy…` returns `null`, for an assertion that an element is absent. Act through `@testing-library/user-event`: call `const user = userEvent.setup()` before `render`, then `await user.click(…)`. It simulates the whole interaction, and refuses to click an element with `pointer-events: none`. In jsdom it clicks a hidden element all the same, so a click does not prove that the element is visible. `fireEvent` dispatches one DOM event.
- **Vitest browser mode** (`vitest-browser-react`). The test runs in a real browser. `const screen = await render(<Component />)`. A locator such as `screen.getByRole('button', { name })` has `.click()` and `.fill()`. `await expect.element(locator)…` retries until the assertion holds.

## What jsdom cannot show

Checked by a run on jsdom 31.0.1.

- It has no layout. `getBoundingClientRect()` returns zeros, and so do `offsetWidth`, `clientHeight`, and `scrollHeight`.
- `element.style` holds inline styles only. `getComputedStyle` reads the rules of a stylesheet, but resolves no length that needs layout: `calc(100% - 10px)` stays that text and does not become pixels.
- `scrollIntoView`, `IntersectionObserver`, `ResizeObserver`, and `matchMedia` do not exist.

A behavior that depends on one of these needs a real browser: Vitest browser mode or Playwright.

## Replacing what leaves the process (Vitest)

- The clock: `vi.useFakeTimers()`, then `vi.setSystemTime(date)`. Call `vi.useRealTimers()` after the test: Vitest does not reset the mocked time between tests.
- The network: Vitest's documentation recommends Mock Service Worker (`msw`), started with `onUnhandledRequest: 'error'` so that a request without a handler fails.
- `vi.mock` is hoisted above the imports. It must stand at the top level of the file: Vitest 5 throws when it stands inside `describe` or `test`.

## A table of cases and a property

- A table of cases: `test.for([...])('name %s', ([input, expected]) => { … })`. The documentation prefers `test.for` to `test.each` in new code.
- A property with fast-check: `await fc.assert(fc.property(<arbitraries>, (values) => { … }))` inside a test. `@fast-check/vitest` gives the same as `test.prop([<arbitraries>])('name', (values) => { … })`, with `test` imported from `@fast-check/vitest`. The callback takes one argument for each arbitrary.
- A failed property prints `{ seed, path }`. Pass that object as the second argument of `fc.assert` to run the failing case again.

## End-to-end (Playwright)

- Find an element by role or label: `page.getByRole('button', { name })`, `page.getByLabel(…)`. A locator waits for its element before it acts.
- Use an assertion that retries: `await expect(locator).toBeVisible()`. `expect(await locator.isVisible()).toBe(true)` checks once and does not wait.
- Each test gets its own browser context.
- One test: `playwright test <file> -g "<pattern>"`. The pattern is a regular expression, tested against one string: the project's name, the file's name, the names of the enclosing `describe` blocks, the test's name, and its tags, divided by spaces. Every test that matches runs.
