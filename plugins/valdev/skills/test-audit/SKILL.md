---
name: test-audit
description: Find where a project's test suite spends its time and which tests earn their place, and write a report with a cut plan. Use when the owner says the tests are slow, says there are too many tests, asks where the test time goes, asks to audit, profile, shrink, or speed up a test suite, or wants a plan before a rewrite of the tests. It changes no test and no code.
---

# test-audit

Find where a test suite spends its time and which of its tests earn their place. The result is a report with a cut plan, short enough for the owner to read in minutes and exact enough for a builder to work from.

A slow suite has two kinds of waste, and each needs its own cure. The runner does work that no test needs: imports, setup, environments, coverage. The suite holds tests that prove nothing the project needs proven. Measure both before you propose anything.

## Rules

1. Change nothing in the project. The only files that you add are the report and the data of the measurement, under `.local/test-audit/`. A probe (step 5) edits a file and restores it at once, and restoring discards an uncommitted change of that file. So probe only a file that has no uncommitted change. Skip the probe of a file that has one, and say so.
2. Put the machine, the command, and the date beside every number. A number comes from a run, a log, or a file, never from memory. A number from an earlier date keeps that date.
3. Mark each effect that you state as "measured" or "expected".
4. Invent no limit and no target: no coverage percentage, no time budget, no number of tests. A target comes only from the owner. Report the plan's numbers against it, and never give the verdict "delete" to a test that proves a demanded behavior in order to reach it.
5. Use the project's own commands. Read them from the project's instructions for agents, its package or project file, and its CI workflow. A run that did not start is "not run", never a run without failures.
6. Propose the simplest change that a measurement supports. Remove work first, then make the remaining work cheaper, then run it in parallel: parallel machines shorten the wait and not the work. Machinery such as shards, test selection, or caches has its own cost and needs its own tests.

## Scope

Steps 1 and 2 cover the whole suite. Steps 3 to 5 cover the modules that the request names. A module is a directory of source files with the tests that exercise them. When the request names no module, take the module with the most test time, and list the others in the report in that order. When the request asks for all modules, take them in that order.

The audit covers the tests and the time inside the test command. What starts a run in the CI, its jobs, their setup, their caches, and their shards are the subject of the skill `ci-audit`: propose no change to them. Where a verdict or a lever moves tests to another run, name the tests and the reason, and leave the run to `ci-audit`.

## Steps

### 1. Measure

Read the reference file for the project's language in `references/`, if there is one. For another language, find in the runner's current documentation how it reports the time of each file.

- **The suite.** Run it once in full with per-file timing. When it cannot run on this machine, say why, and use the data of the newest CI run that ran it in full.
- **The CI.** For one recent run of each kind, such as a pull request and a push to the default branch: the time of each step that runs tests. `references/levers.md` says how to read it.
- **The size.** The number of test files and of tests now. The number of test files at earlier dates, from the git history.

### 2. Split the time

- For each test file: the time of each phase that the runner reports, such as the start of the runner, import, setup, environment, and test bodies. Sum each phase over the suite and over each module.
- Name the largest consumers: the phases, the modules, the files.
- For the files that take the most time, say what each one tests, as far as its path and its imports show. Read their hooks, their fixtures, and the helpers that those call, to find setup that each test pays for again. Do not read the test bodies or the assertions yet: step 3 comes first. A file that tests the project's tooling, such as a CI script, the test setup, or a migration, is not a test of the product.
- Read `references/levers.md`. Keep each lever whose measurement applies.

### 3. List the demand

Do this for a module before you read any of its tests, so that the existing tests cannot anchor the list.

Read the module's source, and its specification where the project has one. List the behaviors that must not break. A behavior is demanded when its silent break would cost a user, money, data, or access. Write one line for each: the behavior, where it lives as `file:function`, and what the break would cost.

### 4. Map the tests to the demand

Open the module's tests. A test is a claim on the suite's time, and it stays only when the demand needs it. Give each test file one verdict. Where a file mixes verdicts, name the tests.

| Verdict | When |
|---|---|
| keep | It proves a demanded behavior at the cheapest level that can fail for the right reason, and no other kept test proves the same |
| merge | It proves a demanded behavior, and another file has the same subject or the same imports: one file takes both |
| move | It proves a demanded behavior at a dearer level than the behavior needs, or it belongs in a run that does not block a merge |
| delete | It proves no demanded behavior |

A test is a candidate for the verdict "delete" when:

- its only assertions are on the calls of a mock;
- it asserts on source text, markup, class names, or the order of internal calls;
- it repeats another test with other data on the same path;
- it tests a library, the framework, or the language.

Check each candidate against the demand list. A candidate that is the only test of a demanded behavior takes another verdict of the table.

List the gaps too: each demanded behavior that no test proves.

### 5. Verify

- Check each finding against the code before it enters the report: a reader who looks for faults also invents them. Mark a finding that you could not check as "not checked".
- Probe each demanded behavior that has a kept test. Run that test alone first. When it fails against the unchanged code, report it as failing, and mark the behavior "not probed". Otherwise break the behavior with one small edit, and run the test again. It must fail on its assertion, not on an import or a type error.
- A kept test that passes against the break does not prove that behavior. Run the module's other tests against the same break. A test that passes without the break and fails on its assertion with it is the behavior's test. When none fails, list the behavior as a gap. Give a new verdict to each test whose behaviors changed.
- Restore the file with `git checkout -- <file>` after each probe, before any other step.
- When the tests cannot run on this machine, mark each behavior "not probed".

### 6. Report

Write the report to `.local/test-audit/<date>.md` in the project. Say so in the reply when git does not ignore that path. Keep the report short by selection: leave out a detail that does not change what its reader does next.

1. **Summary.** The largest consumers of time, and what the plan changes, in a few lines.
2. **Measurements.** The numbers of step 1.
3. **Where the time goes.** The phases of the suite, and the test steps of the CI.
4. **Cut plan.** For each module covered: the demand list, with the test that proves each behavior and the result of its probe; the files to delete, merge, and move, each with its reason; the gaps. Then the number of test files and of tests before and after.
5. **Runner changes.** In the order to make them, so that each one leaves the suite passing. Each with the measurement that supports it, and its effect.
6. **Test policy.** A few lines for the project's instructions for agents: for each finding that new tests would bring back, what a new test must do instead.
7. **Not measured and not covered.** What you did not measure, the modules without a demand pass, the findings not checked, the behaviors not probed. Name the skill `ci-audit` for the CI around the test steps.

End the reply with the largest consumers, the plan's numbers, what was not measured, and one next step.
