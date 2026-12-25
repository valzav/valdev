# TypeScript: Vitest and Playwright

Checked on 2026-12-04 against the documentation of Vitest and of Playwright, and by runs on Vitest 5.1.0. The profile and the random order were checked on 2026-12-24, on Vitest 5.1.2 with its default pool. When a flag fails, read the current documentation.

## The project's command

Run the tests through the project's own script. A `test` script in `package.json` outranks the runner that the lockfile suggests. With Bun, `bun run test` runs that script, and `bun test` runs Bun's own runner on its own set of files. A Vite+ project calls Vitest as `vp test`, with Vitest's flags.

In the commands below, `<vitest command>` is the project's call of Vitest without a subcommand. A script that already holds `run`, as in `"test": "vitest run"`, takes only the flags: Vitest reads a second `run` as a filter, and runs only the files whose path holds that word.

## Vitest

- **The time of each file by phase.** Add this skill's reporter to a full run: `<vitest command> run --reporter=default --reporter=<absolute path of this skill>/scripts/vitest-file-times.mjs`. It writes one record for each test file of each project to `.local/test-audit/file-times.json`, with the file's state, the number of tests, and the time of each phase. A file that failed while it was imported has the state `failed` and an `importMs` of 0. A file that did not run, as after a run that stopped early, has another state and times of 0. Such times are not measurements. It also prints each phase summed over the files. Each run with the reporter replaces the records of the run before. For a second run, such as a part of the suite, set `TEST_AUDIT_OUT` to another path.
- **The phases of a record.** `prepareMs`: Vitest sets up its runner and mocks for the file. `environmentMs`: the environment, such as jsdom, is imported and started. `setupMs`: the setup files are imported. `importMs`: the test file is imported with everything that it imports, and this includes the wait for their transform. `testsMs`: the tests and their hooks run, `beforeAll` and `beforeEach` included. The time that Vitest prints for one test includes its `beforeEach`.
- The built-in JSON reporter (`--reporter=json --outputFile=<path>`) gives a file only the time of its test bodies, so it hides the other phases.
- The `Duration` line at the end of a run gives the phases for the whole run. It names `prepareMs` "worker", and it shows the transform wait as its own phase.
- **Which imports are slow.** `--experimental.importDurations.print` prints the slowest imported modules.
- **Which function takes the time of a file.** `<vitest command> run --no-file-parallelism --execArgv=--cpu-prof --execArgv=--cpu-prof-dir=<directory> <file>` writes a CPU profile, and needs no change of the configuration. Put the directory under `.local/test-audit/`. The profile is JSON: `nodes` is the tree of calls, and `samples` with `timeDeltas`, in microseconds, gives the time of each node. Add the time of a node's children to see what a hook costs. A synchronous child process, such as `spawnSync`, counts for the function that started it. A wait on asynchronous work shows as `(idle)`, without its cause.
- **A random order.** `--sequence.shuffle`, and `--sequence.seed=<seed>` to repeat an order. Vitest prints the seed. Vitest 5.1.2 refuses the option `--seed`, which its newer documentation names.
- **A count without a run.** `<vitest command> list --filesOnly` lists the test files.
- **The environment.** A test file takes a DOM by a `// @vitest-environment jsdom` comment, or by the configuration. Count both.
- **Searches that find candidates for the verdict "delete".** Calls of `vi.mock(`. Assertions with `toHaveBeenCalled`. Tests that read a source file and assert on its text.
- **Settings that the levers name.** `isolate` and `--no-isolate` for isolation between files. `pool`. `projects` for groups of files, each with its own `include`, `environment`, `setupFiles`, and `isolate`. `--coverage`.

## Playwright

- **A count without a run.** `playwright test --list`.
- **Workers and results.** A run starts with "Running N tests using M workers" and ends with the numbers of passed, flaky, and skipped tests.
- **The time of each test.** The `list` reporter prints one line for each test with its time. The JSON reporter gives each test's results with its retries: `PLAYWRIGHT_JSON_OUTPUT_FILE=<path> playwright test --reporter=json`.
- **Settings that the levers name.** `workers`, `fullyParallel`, `retries`, `--grep` with a tag such as `@smoke`, `--fail-on-flaky-tests`.
