# GitHub Actions

Checked on 2026-12-04 against GitHub's documentation, and by runs of `gh` 2.103.3. When a command fails, read `gh <command> --help` and the current documentation.

## Reading

Every command here only reads. Add `--repo <owner>/<repo>` to a `gh run` or a `gh cache` command when the checkout's remote is not the repository on GitHub. `gh api` takes no such flag: its path names the repository.

- **Runs.** `gh run list --limit <n> --json databaseId,workflowName,event,headBranch,headSha,attempt,status,conclusion,createdAt,startedAt,updatedAt`. Without `--limit` it returns 20 runs. `--workflow`, `--event`, `--branch`, `--status`, `--commit`, and `--created` narrow the list.
- **The wait of a run.** `updatedAt` minus `startedAt`, for a run that has ended.
- **A repeated run.** `attempt` is above 1. The list shows only the newest attempt: `startedAt` and `updatedAt` are its times, and `createdAt` is the time of the first attempt. `gh run view <id> --attempt <n> --json conclusion,startedAt,updatedAt,jobs` reads an earlier attempt.
- **Two runs for one commit.** Group the runs of a workflow by `headSha`. A commit with a `push` run and a `pull_request` run has two.
- **Jobs and steps.** `gh run view <id> --json jobs`. Each job has `name`, `databaseId`, `conclusion`, `startedAt`, and `completedAt`, and its `steps` have the same times. The runner time of a run is the sum of the times of its jobs that ran. A job with the `conclusion` `skipped` used no runner, and its two times are not a duration: leave it out.
- **The wait for a runner.** `gh api "repos/<owner>/<repo>/actions/runs/<id>/jobs?per_page=100"`. Each job has `created_at`, `started_at`, `labels`, and `runner_name`. GitHub creates a job when the jobs that it waits for have ended, so `started_at` minus `created_at` is the job's wait for a runner.
- **A log.** `gh run view <id> --log --job <job id>`. Each line has the job, the step, a timestamp, and the text. The difference between two timestamps is the time of what lies between them. `--log-failed` gives only the failed steps.
- **Which job waits for which.** `needs` in the workflow file.
- **A workflow file at a commit.** `git show <sha>:.github/workflows/<file>`, with the run's `headSha`. For a run of a pull request, that commit is the head of its branch, and the run read the file of the merge into the base branch. When only the base branch changed the file after the branch left it, the run read the base branch's file as it was when the run was created. When both changed it, the run read a merge of the two: take another run, or mark what the file tells as "not checked".
- **The files that a push changed.** `git diff --name-only <older sha> <sha>`, where the older commit is the `headSha` of the run before it on that branch. When a push between the two started no run, the list is the net change of both pushes.
- **Caches.** `gh cache list --json key,ref,sizeInBytes,createdAt,lastAccessedAt`. In a log, a step of `actions/cache` that restores prints `Cache hit for: <key>`, the size, and `Cache restored from key: <key>`. It prints `Cache hit for restore-key: <key>` when only a restore key matched, and `Cache not found for input keys: <keys>` when nothing matched. The step's own times give the time of the restore. `actions/cache` saves in a step of its own at the end of the job, named `Post <name of the step>`, and saves nothing there after a hit on the whole key. `actions/cache/save` saves in its own step. Another action can print other lines: read its step in a log.
- **The checks that block a merge.** `gh api repos/<owner>/<repo>/branches/<branch>` gives `protection.required_status_checks`. `gh api repos/<owner>/<repo>/rules/branches/<branch>` gives the rules of the rulesets. When both are empty, GitHub blocks no merge on a check: find in the project's instructions what does.

`gh api` sends a GET request unless a parameter is added: then it sends a POST. Use it without `-f`, `-F`, `--input`, and `--method`.

## Settings that the levers name

- **What starts a run.** `on.push.branches` limits the branches of a push. A `pull_request` workflow runs for the activity types `opened`, `synchronize`, and `reopened`, unless `types` names others. Its run tests the merge of the pull request into the base branch (`refs/pull/<number>/merge`), not the head of the branch.
- **Cancelling.** `concurrency` with a `group`. By default, a run that waits in the same group is cancelled when a new one is queued. With `queue: max`, the waiting runs stay in line. With `cancel-in-progress: true`, the run that is going is cancelled too.
- **Order of jobs.** `needs`. When a job fails or is skipped, every job that needs it is skipped, unless its `if` says otherwise. For a job that must run after a failure, GitHub recommends `if: ${{ !cancelled() }}` over `always()`.
- **Paths.** `paths` and `paths-ignore` under `on.push`, `on.pull_request`, and `on.pull_request_target` decide whether the whole workflow runs. One event takes one of the two, not both. A push of a tag ignores them.
- **Cache scope.** A run restores a cache from its own branch or from the default branch. A run of a pull request also restores from the base branch. It does not restore from a sibling branch. A cache that a pull request's run saves can be restored only by that pull request. When the repository's cache storage is full, GitHub deletes the caches that were read longest ago.
- **Getting the code.** `actions/checkout` fetches one commit by default: `fetch-depth: 1`. `fetch-depth: 0` fetches the whole history. `filter` makes a partial clone, and `sparse-checkout` limits the paths.

## Traps

1. **A skipped workflow blocks a merge.** When a path filter, a branch filter, or a commit message skips a workflow, its checks stay "Pending". A pull request that requires those checks cannot merge. So never put a path filter on a workflow whose check blocks a merge: decide by paths in an `if` of a job.
2. **A skipped job counts as passed.** A job that an `if` skips reports "Success", and does not block a merge even when it is required. By this rule and the rule of `needs`, a required job is skipped, and counts as passed, when a job that it needs has failed. A fix that adds an `if` or a `needs` to a required job must keep a failure visible. The usual way is one last job as the required check, under `if: ${{ !cancelled() }}`. It fails when a job that the change needed has the result `failure`, `cancelled`, or `skipped`, and passes when a job was skipped because the change did not need it. It does not judge a job that blocks no merge today.
