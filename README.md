# valdev

Skills that help a coding agent keep a test suite small and a CI fast. valdev is a plugin for Claude Code and OpenAI Codex.

| Skill | Use it when | What you get |
|---|---|---|
| `test-audit` | The tests are slow, or there are too many of them | A report: where the time goes, a verdict for each test file (keep, merge, move, or delete), the behaviors that no test proves, and the changes to the runner |
| `test-write` | A change needs tests, or a module's tests need a rewrite | Tests, each of which proves a behavior that must not break, and has been seen to fail |
| `ci-audit` | The CI is slow, or uses too many runner minutes | A report: what sets the wait, where the runner time goes, and a ranked plan of fixes |

The two audits change no code, no test, and no workflow. To check a test, `test-audit` breaks the code once and restores it.

The skills follow four principles:

- **A test earns its place by failing when a behavior that matters breaks.** Every other test costs time and hides the tests that matter.
- **Measure before you propose.** Each number has its source, and each effect is marked "measured" or "expected".
- **Remove work before you make it faster.** Parallel machines come last: they shorten the wait and not the work.
- **Targets are yours.** A skill invents no coverage percentage, no time budget, and no number of tests.

valdev is in early development: expect changes between releases.

## Install

In Claude Code:

```bash
claude plugin marketplace add valzav/valdev
claude plugin install valdev@valdev
```

In Codex:

```bash
codex plugin marketplace add valzav/valdev
codex plugin add valdev@valdev
```

Or run the install script from a clone. It installs or updates valdev in each of the two CLIs that is on `PATH`, and needs `jq`. `--dry-run` prints the commands without running them.

```bash
sh scripts/install.sh
```

## Use

Call a skill as `/valdev:<name>` in Claude Code and as `$valdev:<name>` in Codex, in the project that you want to work on. You can add a request:

```text
/valdev:test-audit src/billing
/valdev:ci-audit Our CI uses too many runner minutes.
/valdev:test-write Carry out the cut plan for src/billing.
```

An audit writes its report to `.local/test-audit/<date>.md` or `.local/ci-audit/<date>.md` in the project. Add `.local/` to `.gitignore` if you do not want to commit it.

What each skill knows in detail:

| Skill | Tools |
|---|---|
| `test-audit` | Vitest, Playwright, pytest |
| `test-write` | Vitest, Testing Library, fast-check, Playwright, pytest, Hypothesis |
| `ci-audit` | GitHub Actions, read through the `gh` CLI |

For another runner, the audits read its current documentation.

## From a slow suite to a small one

1. **Audit the tests.** Run `/valdev:test-audit`. It runs the suite once, and plans the cuts for the module with the most test time, unless you name another. It does not probe a file that has uncommitted changes, so commit your work first.
2. **Read the report and decide.** Some questions are yours: which tests must block a merge, and whether a target such as "half the tests" holds. The audit never marks a test that proves a needed behavior for deletion to reach a target.
3. **Change the runner.** Make the report's changes in the order that it gives. Each one leaves the suite passing.
4. **Audit the CI.** Run `/valdev:ci-audit`. A fix marked "fewer checks" is yours to decide: the report says which changes would lose which check.
5. **Cut one module.** On a branch, run `/valdev:test-write` and name the module and its cut plan. It writes a test for each gap, deletes what the plan deletes, and gives the numbers before and after.
6. **Repeat for the next module.** The report lists the other modules by their test time.
7. **Keep it small.** Put the test policy of the report into your project's `AGENTS.md` or `CLAUDE.md`. Otherwise every new task adds tests, and the suite grows back.

To see the effect of a change, run the audit again. Compare a number only with one from the same command on the same machine.

## Limits

- The skills have been run in Claude Code. They install in Codex, but have not been tested there.
- An audit of a large suite takes long and uses many tokens. Name one module to keep it small.
- An agent carries out the skills, so read a plan before you act on it.

## Development

- `plugins/valdev/` is the plugin. An installation copies only this folder.
- To load the skills from a clone, run `claude --plugin-dir plugins/valdev`.
- `scripts/check.sh` checks the manifests, the scripts, and the eval cases. It needs [uv](https://docs.astral.sh/uv/). The CI runs it on each pull request.
- [evals/](evals/README.md) tests the skills on small staged projects. A batch starts paid Claude Code sessions without a sandbox: read its README first.
- [AGENTS.md](AGENTS.md) holds the rules for a change of a skill.

To release a version:

1. Set `version` in `plugins/valdev/.codex-plugin/plugin.json`, in a pull request. Codex keys its cache by this version. Claude Code keys its cache by the commit, so its manifest has no version.
2. Tag the merge commit `v<version>`, push the tag, and create a GitHub release from it.

## Credits

The testing skills take ideas from the testing plugin of [laurigates/claude-plugins](https://github.com/laurigates/claude-plugins) (MIT). `ci-audit` takes ideas from the [CI playbooks of StarSling](https://starsling.dev/ci-playbooks), and no numbers. Both are stated in valdev's own words.

## License

[MIT](LICENSE)
