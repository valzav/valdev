# Python: pytest

Checked on 2026-12-04 against the documentation of pytest, and by runs on pytest 9.1.1 and Python 3.14.10. The plugins for a random order were read in the documentation on 2026-12-24, and not run. When a flag fails, read the current documentation.

## The project's command

Run pytest through the project's own command, such as `uv run pytest`. Read it from the project's instructions for agents and its CI workflow.

## pytest

- **The time of each test by phase.** Add `--durations=0 -vv` to a full run. pytest then prints, under "slowest durations", one line for each phase of each test: the time, the phase (`setup`, `call`, or `teardown`), and the test's id. Without `-vv` it hides a phase shorter than 0.005 s. Sum the lines by file.
- **What a phase holds.** `setup` and `teardown` are the fixtures of the test. `call` is the test body. pytest charges the setup of a fixture that tests share, such as one of scope `session`, to the first test that needs it, and its teardown to the test during which the fixture ends. That test need not use the fixture. Count such a cost for the suite, not for the file of that test.
- **The time outside the tests.** The last line of a run gives the wall time. The wall time minus the sum of the phases is what the run spends outside the tests, such as start-up, imports, and plugins. This holds for a run in one process: the phases of parallel workers, such as those of pytest-xdist, overlap.
- **The time of collection, and a count without a run.** `<pytest command> --collect-only -q` imports every test file and runs no test. Its last line gives the number of tests and the time. That time holds the imports and what else collection does, such as the hooks of plugins.
- **A random order.** pytest has no option for it. Its documentation names the plugins pytest-randomly and pytest-random-order. When the project has neither, the plan names the new dependency.
- **Searches that find candidates for the verdict "delete".** Uses of `unittest.mock`: `patch(`, `MagicMock`, and assertions such as `assert_called`. Tests that read a source file and assert on its text.
- **Settings that the levers name.** The `scope` of a fixture: a fixture of scope `function` runs again for each test, and the tests of one module or of the whole session share a fixture of scope `module` or `session`. `--cov` of pytest-cov, when the project has it.

## A probe that runs the old code

Python reuses the cached bytecode of a module while the source file keeps its size and its modification time, counted in whole seconds. A probe that keeps the size of the file, made within a second of the edit before it, does not take effect: the test runs the earlier code, and can pass against the break. Set `PYTHONDONTWRITEBYTECODE=1` for every run while you probe, so that no run leaves bytecode behind.
