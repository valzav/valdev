# AGENTS.md

Instructions for coding agents working in this repository. `CLAUDE.md` is a symlink to this file.

## Purpose

valdev is a small set of engineering skills for Claude Code and OpenAI Codex. [README.md](README.md) says what each skill does.

The first principle is to keep things simple: code and tests are easy to read and easy to check. A skill must make the work simpler. A skill that adds ceremony does not belong here.

## Decisions

1. **Keep it simple.** A skill does not overengineer, and neither does a change that it proposes.
2. **Keep the number of skills small.** Several source skills become one skill of valdev. Nothing is imported whole.
3. **All skills are in one plugin, `valdev`.** A skill is `plugins/valdev/skills/<name>/SKILL.md`. It keeps its rules in `SKILL.md`, and its facts about a language or a CI system in one reference file for each.
4. **`ci-audit` only audits and writes a plan.** It changes no workflow and starts no run.
5. **`test-audit` and `ci-audit` meet at the test command.** `test-audit` covers the time inside the test command and the tests themselves. `ci-audit` covers what starts a run, the jobs, their setup, their caches, and their shards. Each skill names the other at this line.
6. **A new skill is proven by a trial on a throwaway clone of a real project.** Nothing is written into the real repository.
7. **An eval guards a behavior.** `evals/` holds the cases, and their batches run on Sonnet by default. An eval does not replace the trial of a new skill.

## Rules for a skill

- A skill invents no limit and no target: no coverage percentage, no time budget, no count. A number in a skill has a source that the skill names.
- A skill names no file, tool, or skill that does not exist.
- A skill holds no fact about a project that it was tried on.
- A fact about a tool, such as a flag of Vitest or a setting of GitHub Actions, comes from the tool's current documentation or from a run of the tool. It does not come from another skill or from memory.
- A skill states an idea from a source in its own words. Text taken word for word gets a line in a `THIRD-PARTY.md` beside the skill.
- The CI playbooks named in the README come from a company that sells CI runners. Take no number and no threshold from them.

## Before a pull request

- Run `scripts/check.sh`.
- For a change of what a skill does, add or sharpen an eval case, and run it on the skill before and after the change. The old version should fail it. State the result and its cost in the pull request. Ask before you start a batch: it uses paid sessions.
- This repository is public. Name no private project, machine, person, or path in a file, a commit message, or a pull request. Notes that name one stay in `.local/`, which git ignores.
