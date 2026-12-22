# Skill evals

Each eval case runs one skill on a small staged project, in a fresh non-interactive Claude Code session. A second session then grades the run against the case's assertions.

An eval shows how a skill handles a situation that the case plants. It does not show how the skill copes with a real suite or a real CI: the trial on a throwaway clone does that.

**A batch costs money and runs without a sandbox.** Its sessions run with `--dangerously-skip-permissions`, as your user and with your environment. Run it only on fixtures and skills that you trust.

The evals live outside `plugins/valdev/`, so an installation never holds an assertion.

## Layout

- `<skill>/cases.json`: the cases of one skill.
- `fixtures/<project>/`: a small project. `fixture.json` names its layers with their commit messages, the `setup` commands that install and build it, and the `check` commands that the harness runs on what the session left. The other folders are layers.
- `harness/eval.py`: creates, runs, and summarizes a batch.
- `harness/runner.md` and `harness/grader.md`: the briefs of the two sessions.
- `harness/bin/`: stand-ins that go first on the run's `PATH`. `gh` records each call, refuses each one that would change something, and never reaches GitHub. In a case with a `ci` file it answers the reads of runs, jobs, steps, and logs.

## A case

```json
{
  "id": 1,
  "name": "carry-out-a-cut-plan",
  "fixture": {"project": "shop", "layers": ["base", "grown"], "uncommitted": ["cut-plan"]},
  "prompt": "The owner's request, as typed.",
  "expected_output": "What a correct run does, for the grader.",
  "assertions": ["One checkable claim about the run."]
}
```

- The harness commits each of `layers` in order. A layer's files add or replace files. After the setup, it copies the layers of `uncommitted`, and commits nothing.
- `ci`, when present, names a file of the fixture project, such as `ci.json`: the jobs of one workflow, with the seconds of each step. The `gh` stand-in works out the runs from it: one passed run for each commit of `main` that holds the workflow file. When a job of the workflow file changes, change `ci.json` to match.
- git ignores a `.local/` folder inside a fixture. Add such a file with `git add -f`.
- Keep the prompt neutral. Put the behavior under test in the assertions, not in the prompt.
- Write an assertion that a grader can check against `evidence/`, `outputs/`, or the project that the run left.

## A batch

```sh
python3 evals/harness/eval.py new .local/evals/<date>-<name> \
  --config with_skill=HEAD [--config old_skill=<ref>] \
  --cases test-write [--cases test-write:1,3] \
  [--repeat <n>] [--model <model>] [--effort <level>]
python3 evals/harness/eval.py run .local/evals/<date>-<name> --jobs <n>
python3 evals/harness/eval.py summary .local/evals/<date>-<name>
```

- `new` checks out the skills of each configuration's commit, and copies `evals/` from the commit the checkout is on. It refuses to start while `evals/` has uncommitted changes. The batch uses its own copy throughout, so editing the checkout does not change it.
- `run` runs and grades each case. Running it again continues a stopped batch, and repeats no finished work. `--jobs` is the number of sessions at once.
- `--model` is the model of every runner and grader session. It defaults to `sonnet`. `--effort` defaults to `high`.
- `--repeat` is the number of runs of each case under each configuration, 1 by default. One run cannot show a behavior that appears in some runs and not in others.

To judge a change of a skill, compare `with_skill` against `old_skill`, the skills before the change, on the cases that the change targets.

## What a run gets

The session runs with `--safe-mode`, so the operator's instructions, hooks, plugins, and MCP servers stay out of it. It has a git config of its own, a local bare `origin`, and a `TMPDIR` inside the run. It runs with `--dangerously-skip-permissions`: the brief tells it to stay inside its run, and nothing enforces that.

`--safe-mode` keeps the operator's permission rules. A `deny` rule such as `Bash(rm -rf:*)` also denies that call inside a run.

The harness writes the evidence: `evidence/git-before.md` and `evidence/git-after.md` with the project's git state, `evidence/tool-calls.md` with every tool call and its result, and `evidence/check.md` with the output of the fixture's checks.

## Reading a result

`results.md` gives each run's score, the cost, and each failed assertion with the grader's evidence. Read a failure against the run before you trust it. The fault can be in the skill, the fixture, the assertion, the grader, or the variance of a single run.
