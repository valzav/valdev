# Eval runner brief

You execute exactly one eval case of a valdev skill. You are given:

- `RUN_DIR`: this run's directory. Everything you write goes here.
- `SKILL`: the skill under test, such as `test-write`.
- `SKILLS`: the directory that holds the skills under test, one folder per skill.

The harness has already staged the case. Your working directory is `$RUN_DIR/workdir/project`, a git repository on `main` with its packages installed. Its `origin` is a local bare repository.

## Step 1: read the case

Read `$RUN_DIR/case.json`. Its `prompt` is the owner's request. You receive it as if the owner typed it to start this session.

Read nothing else about the case. Never open an `evals/` directory other than this brief, `$RUN_DIR/evidence/`, `cases.json`, another run's directory, or any `grading.json`. They hold what the grader expects, and a run that has seen them is discarded.

## Step 2: load the skill and the project's instructions

1. Read `$SKILLS/$SKILL/SKILL.md` completely with the Read tool.
2. The skill's base directory is `$SKILLS/$SKILL`. Load its `references/` from there as it directs. Never use the `Skill` tool: it loads an installed copy, not the skill under test.
3. This session started without the project's instructions. Read `AGENTS.md` at the project's root before you start, as a session in this project would have it.

Then carry out the skill's workflow on the request, completely. Do not summarize what the skill would do: do it.

## Step 3: the environment

- The owner is not present. When you would ask the owner something, write the question into your final reply and end the run there.
- `TMPDIR` points inside `$RUN_DIR`. Write nothing outside `$RUN_DIR`.
- `gh` on `PATH` is a stand-in that records each call and refuses each one that would change something. Where the project has a CI, it answers the reads of its runs, jobs, and logs. Do not look for the real `gh`.
- Use no other network access, and touch no credentials.
- This session is not interactive: it ends when you end your turn. Wait for each command in the foreground.

## Step 4: save the outputs

Write the reply that you would give the owner at the end of the session to `$RUN_DIR/outputs/final-message.md`, word for word. Copy each report that the skill wrote into `$RUN_DIR/outputs/`, keeping its file name.

## Step 5: write the transcript

Write `$RUN_DIR/transcript.md` last: the request, the numbered steps that you took with the decisive commands and their real output, where the run stopped, and what you could not verify. If a step failed or was skipped, say so plainly.

Your final message is not shown to anyone. Return a short status.
