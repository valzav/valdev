# Levers

A lever is a change to the CI that removes wait or runner time. The first column is its measurement. The last column says what the lever does to the checks, for rule 6. For the syntax of a setting, read `github-actions.md` and the current documentation.

## Work that should not start

| The measurement shows | Lever | Checks |
|---|---|---|
| One commit starts two runs of the same jobs, such as one for the push and one for the pull request | One run for one change. Let a push start a run only on the branches that take merges | same for a branch with a pull request. Fewer for a push to a branch without one: it gets its checks when its pull request opens |
| Runs start on activity that changes no code, such as a label or an edit of the description | Start a run only on the kinds of activity that change the code | same, unless a job reads what the activity changed, such as a label |
| A newer push to the same branch or pull request arrives while a run is going, and the old run goes on to its end. Count the runs that a newer one replaced, and the time that they took after it started | Cancel the run that a newer push replaced | same on a pull request: its newest commit gets every check. Fewer on the default branch or a release branch: there a commit loses its result |
| Runs whose changed files no job reads. Take the files that each recent run changed, and compare them with the files that each job reads | Decide by the changed paths, inside the workflow, which jobs run | fewer: the list of paths is a claim, and a wrong list skips a check that mattered |
| Each merge runs the same jobs twice: on the pull request, and on the push that the merge makes. Count the push runs that failed after their pull request had passed | Do not repeat on the push a job that passed on the same tree in the pull request | same when the pushed tree equals the tree that the pull request's run tested. Fewer when the base branch moved between that run and the merge |
| A slow job rarely fails, or fails only together with a faster job. Count its failures in the window, and what each one caught | The job can block the merge, run after the merge, or run on a schedule | fewer |
| Every run runs every test, and the recent changes reach few of them. Compare the files that each run changed with what the tests read | Run only the tests that the change can break. The plan has the builder prove the selection before a merge depends on it. A list of the tests that it picks is no proof: break the code of a module on purpose, and see that the selection picks a test that fails | fewer: a test that the selection misses runs later, or not at all. Say where every test still runs |
| Test selection exists. Count the recent runs that it narrowed | Selection that rarely narrows a run is machinery without effect. Find what sends it back to the full run | same |

## Work that one run does more than once

| The measurement shows | Lever | Checks |
|---|---|---|
| Several jobs build the same thing. Count the builds of one run in its logs | Build once, and hand the result to the jobs that need it | same |
| Short jobs each pay for their own start, checkout, and install, and the setup is a large share of each | Fewer jobs: one job runs the short checks one after another. This saves runner time. It lengthens the wait when the joined job ends later than the chain that sets the wait today. A failure of any part now also skips each job that needs the joined job, such as a publish: name those jobs in the risk | same when every check of the joined job still runs after another one fails, and no other check needs the joined job. Fewer when a check needs it: a failure of one part, such as the lint, then skips that check |
| A job waits for a job, takes no file and no output from it, and may run when it fails. A job that must not run after a failure, such as a publish after the tests, keeps its link | Remove that link. The wait gets shorter only when the link is on the chain that sets it. The job then also runs when the other job fails: count that runner time | same |

## Work that can be cheaper

| The measurement shows | Lever | Checks |
|---|---|---|
| Install or build is a large share of a job, and no cache restores anything | Cache what does not change between runs | same |
| A cache is not found in many runs. Count the hits and the misses in the logs | Find what changes its key between runs, and which branch saved it. A run can restore a cache only from some branches: save the shared cache from the runs of the default branch | same |
| A cache takes as long to restore and save as the work that it replaces | Drop that cache | same |
| Getting the code takes long: the whole history, or large files | Fetch only what the job reads | same |
| A job installs what it never uses, such as browsers in a lint job | Install only what the job needs | same |
| One tool takes most of a job, such as a type check, a lint, or a format check, and a faster tool does the same task | Change the tool only when both report the same errors on the project. Run both and compare their output first | same when the outputs match |
| A step sleeps for a fixed time until a service is up | Ask the service until it answers | same |
| Runs fail only on format or lint. Count them | Run the same check before the commit, so that the run is not spent. The check in the CI stays | same |

## Parallel machines, last

| The measurement shows | Lever | Checks |
|---|---|---|
| One job sets the wait, and its work can be split | Split it over machines. The parts must share no data. Each machine pays the setup again, so the runner time grows | same |
| The shards of one job take different times. The wait is the slowest shard, and an even split would bring it near the mean | Fill the shards by the recorded time of their tests | same |
| A job uses one worker on a runner that has more processors | Give the job more workers. The audit starts no run, so it states no saving for this fix: the builder measures the job on that runner | same |

A job that is already split needs a measurement, not a lever. Add up the machines' times, and compare the sum over time. A split hides growth: the wait stays level while the sum climbs.

## Runs that fail and then pass

| The measurement shows | Lever | Checks |
|---|---|---|
| Runs passed on a later attempt at the same commit. Count them, and name the step that failed first | Each failed attempt adds its wait and its runner time. Cure the cause of the failure | same |
| A job repeats its failing tests inside the run. Count the repeated tests in the log | A repeat multiplies the time and hides a defect. Name the tests. Repeat only a failure of the infrastructure, such as a lost runner or a failed download | same |
