# Levers

A lever is a change to the runner or to the suite that removes time. For each lever that applies, name the number that showed it. For the exact syntax of a setting, read the tool's current documentation.

## Reading the time of the test steps in the CI (GitHub Actions)

- The recent runs, to pick one of each kind: `gh run list --workflow <file> --json databaseId,event,headBranch,conclusion,startedAt,updatedAt`.
- Jobs and steps of one run: `gh run view <id> --json jobs`. Each job and each step has `startedAt` and `completedAt`.
- The log of one job: `gh run view <id> --log --job <job id>`. When the runner prints the time of each test or of each file, the log holds it.

## The suite

| The measurement shows | Lever |
|---|---|
| Import, or the start of the runner for each file, is a large share of the summed file time | Fewer test files: merge files with the same subject. Lighter imports: a test imports the unit under test, not a module that pulls in the application. Tests that share no state run without isolation between files, so that a worker loads a module once |
| Files pay for a setup or an environment that they do not use | Split the suite into groups by what a test needs, such as plain logic, a DOM, or a database. Each group gets only its own setup and environment |
| Each test pays again for the same costly setup, such as a build, a repository, or a filled database | Build it once for the tests that share it, and reset only what a test changes, or give that test its own. The tests can then depend on each other through what they share. The builder runs them in a random order to look for that: name this risk and this check in the plan |
| Test bodies hold a large share of the time, and they do not wait on a service | Profile the file with the most time, name the cause, and remove it. Examples are a new process for each test, a fixed sleep, and the computation of styles in a simulated DOM |
| A few files hold a large share of the time | Read those files first. A test of tooling runs when the tooling changes, not on every change of the product |
| Every run collects coverage | Time one run with coverage and one without. Collect coverage in the run whose report someone reads |
| Most test bodies wait on a service, such as a database | Fewer tests at that level: a rule that needs no service is tested without one |
| The same full run is much faster on the developer's machine than on the CI runner | Give the time of the same command on both. What runs in the CI, and on which runner, is the subject of the skill `ci-audit` |

## End-to-end tests

| The measurement shows | Lever |
|---|---|
| One worker runs all the tests | Parallel workers. They need data that tests do not share |
| Generated tests take a large share: one test for each combination of page, theme, state, or role | Ask of each axis whether one combination can fail while another passes. Where it cannot, keep one test. A matrix that produces a report, such as screenshots, belongs in a run whose report someone reads |
| Tests pass on a retry | A retry multiplies time and hides a defect. Count the retried tests and name them |
| The browser tests a behavior that a cheaper level can prove | Move it down. Keep in the browser what only a browser can prove, such as a journey across pages that must work |
