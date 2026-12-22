---
name: ci-audit
description: Find where a project's CI spends its wait and its runner time, and write a report with a ranked plan of fixes. Use when the owner says the CI is slow, takes too long, or costs too much, asks where the CI's time goes, or asks to audit, optimize, or speed up the CI, the pipeline, or the GitHub Actions workflows. It changes no workflow and starts no run.
---

# ci-audit

Find where a project's CI spends its time, and which fix pays most. The result is a report with a ranked plan, short enough for the owner to read in minutes and exact enough for a builder to work from.

The wait is the time from the start of a run to its result. The runner time is the sum of the times of the run's jobs.

## Rules

1. Change nothing. Edit no workflow and no setting of the repository. Start, cancel, and repeat no run. Use the forge's command-line tool only to read. The only files that you add are the report and the data of the measurement, under `.local/ci-audit/`.
2. Give every number its source: the run's id, its date, the runner's label, and the command that read it. A number comes from a run, a log, or a file, never from memory. Mark each effect that you state as "measured" or "expected". A count taken from the runs is measured. An estimate shows its arithmetic.
3. Give the wait and the runner time as two numbers, for every run and for every fix.
4. Invent no limit and no target: no time budget, no number of jobs, no share of cache hits. A target comes only from the owner.
5. Cure in this order: work that should not start, work that one run does more than once, work that can be cheaper, and parallel machines last. Parallel machines shorten the wait and not the work.
6. Mark each fix as "same checks" or "fewer checks". A fix has fewer checks when, after it, some change gets a check later than today or not at all. For such a fix, say which check and which changes, and give that check's failures in the window. The owner decides it. Never propose to delete or disable a test, to let a failing step pass, or to hide a failure behind a retry.
7. Read a workflow file at the commit of the run that you measure. The checkout can be older or newer than the run.

## Steps

### 1. Measure

Read `references/github-actions.md`. For another CI system, find in its current documentation how to read the same numbers.

- **The demand.** Read the project's instructions for agents, and its specification where it has one. Note what they demand of the CI, such as a check that must run on every push.
- **The window.** Take the recent runs of every workflow: enough to hold several runs of each kind. A kind of run is a workflow with what started it, such as a pull request or a push to the default branch. State the window beside every rate: its first and last date, and its number of runs.
- **The kinds of run.** For each kind: the number of runs, the runs in a day, the wait, and the results: passed, failed, cancelled, and repeated. When the wait of a kind changes over the window, say when and by how much, and take its typical run from its newest runs. Go on with the kinds that hold the most wait or the most runner time, and name the kinds that you leave out.
- **One typical run of each kind:** a run that passed, with a wait near the middle of its kind. A kind without a passed run has none: say so. Each job with its start, its end, its wait for a runner, and its steps. Which job waits for which. The runner time of the run.

### 2. Split the time

- For each job of a typical run: the time to get the code, to install, to restore and save caches, to build, to do the job's own work, and to upload.
- Name the chain that sets the wait: start at the job that ends last, and go back through the jobs that it waited for.
- Name the work that one run does more than once, such as the same install or the same build in several jobs.
- Which tests the project needs, and what makes a test command slow inside, is the subject of the skill `test-audit`: name it, and judge no test.

### 3. Find the waste

Read `references/levers.md`, in the order of rule 5. Take the measurement of each lever. Keep each lever whose measurement applies. Give the measurement of each other lever in one line.

### 4. Estimate each fix

A kept lever becomes a fix: what to change, with the workflow and the job named. For each fix, give:

- the wait that it removes from one run of each kind: the wait today, minus the wait with the fix, worked out from the jobs' times and the links that remain. A run that no longer starts loses its whole wait. A fix off the chain that sets the wait removes none;
- that wait, times the runs in a day that the fix reaches;
- the runner time that it removes in a day.

Rank the fixes by what the request asks to shorten. For a request about cost, that is the runner time: the report gives time, not money. When the request names nothing, rank them by the wait saved in a day. The fixes that save no wait follow, by the runner time saved in a day. A fix whose saving the audit cannot state without a run comes last, with its saving marked "not known", and stays out of the wait after the plan. The order of rule 5 is the order of the search, not of the ranking. It breaks a tie.

Savings do not add up. A run that no longer starts gains nothing from a faster job, and when a fix shortens the chain, another job sets the wait. So give the wait of each kind of run after the whole plan, from the chain that remains.

### 5. Verify

- Check each finding against the workflow file and the log before it enters the report: a reader who looks for faults also invents them. Mark a finding that you could not check as "not checked".
- Check each fix against rule 6, against the traps in `references/github-actions.md`, and against the demand of step 1. A fix that the project's own documents forbid is an owner decision: name the document.

### 6. Report

Write the report to `.local/ci-audit/<date>.md` in the project. When that file exists, keep it, and add the time to the new file's name. Say so in the reply when git does not ignore that path. Keep the report short by selection: leave out a detail that does not change what its reader does next.

1. **Summary.** What sets the wait of each kind of run, where the runner time goes, and the top of the plan, in a few lines.
2. **Measurements.** The window, the kinds of run, and the typical runs.
3. **Where the time goes.** The chain that sets the wait, the split of the jobs, and the repeated work.
4. **Plan.** One table in the order of the ranking: the fix, its measurement, the wait saved in one run and in a day, the runner time saved in a day, "measured" or "expected", and "same checks" or "fewer checks". Under the table, for each fix: what to change, and its risk. Then the wait of each kind of run after the plan, and the levers that do not apply, each with its measurement in one line.
5. **Owner decisions.** For each fix with fewer checks, and for each fix that a document of the project forbids: the question, and what each answer costs.
6. **Not measured and not checked.**

End the reply with what sets the wait, the top of the plan with its savings, the owner decisions, what was not measured, and one next step.
