#!/usr/bin/env python3
"""Run valdev's skill evals: create a batch, run and grade its cases, and summarize it.

See evals/README.md for the protocol.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
# The shipped skills, inside the plugin folder that installs copy.
SKILLS = "plugins/valdev/skills"
# The time of a fixture's first commit, so that two runs of a case start from the same commit ids.
FIRST_COMMIT = datetime(2026, 12, 14, 8, tzinfo=UTC)


def git(*args: str, cwd: Path | None = None, env: dict | None = None) -> str:
    result = subprocess.run(
        ["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True
    )
    return result.stdout.strip()


def write_json(path: Path, data) -> None:
    """Write by temporary file and rename, so that a reader never sees a partial file."""
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False, suffix=".tmp") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(f.name, path)


def load_cases(evals: Path, selectors: list[str]) -> list[tuple[str, dict]]:
    """Return (skill, case) pairs. A selector is `skill` or `skill:1,3`."""
    chosen = []
    for selector in selectors:
        skill, _, ids = selector.partition(":")
        cases = json.loads((evals / skill / "cases.json").read_text())["cases"]
        wanted = {int(i) for i in ids.split(",")} if ids else None
        if wanted and wanted - {c["id"] for c in cases}:
            sys.exit(f"{skill}: no case {sorted(wanted - {c['id'] for c in cases})}")
        chosen += [(skill, c) for c in cases if wanted is None or c["id"] in wanted]
    return chosen


# --- new -----------------------------------------------------------------------------------------


def cmd_new(args) -> None:
    batch = args.batch.resolve()
    if batch.exists():
        sys.exit(f"{batch} exists; a batch is created once")
    configs = {}
    for spec in args.config:
        name, _, ref = spec.partition("=")
        if not ref:
            sys.exit(f"--config {spec}: expected NAME=REF")
        configs[name] = git("rev-parse", "--verify", f"{ref}^{{commit}}", cwd=REPO)
    # The batch freezes evals/ from the commit this code comes from, so that its harness, briefs,
    # stand-ins, and cases are one protocol.
    if git("status", "--porcelain", "--", "evals", cwd=REPO):
        sys.exit("evals/ has uncommitted changes; commit them before creating a batch")
    evals_commit = git("rev-parse", "HEAD", cwd=REPO)

    batch.mkdir(parents=True)
    # Only the skills of each configuration, so that no eval definition is on disk next to them.
    for name, sha in configs.items():
        snap = batch / f"snap-{name}"
        git("clone", "-q", "--no-checkout", str(REPO), str(snap))
        git("sparse-checkout", "set", SKILLS, cwd=snap)
        git("checkout", "-q", "--detach", sha, cwd=snap)
    archive = subprocess.run(
        ["git", "archive", evals_commit, "evals"],
        cwd=REPO,
        check=True,
        capture_output=True,
    )
    subprocess.run(["tar", "-x", "-C", str(batch)], input=archive.stdout, check=True)

    cases = load_cases(batch / "evals", args.cases)
    write_json(
        batch / "batch.json",
        {
            "created": datetime.now(UTC).isoformat(timespec="seconds"),
            "configs": configs,
            "evals_commit": evals_commit,
            "repeat": args.repeat,
            "model": args.model,
            "effort": args.effort,
            "cases": [{"skill": s, "id": c["id"], "name": c["name"]} for s, c in cases],
        },
    )
    print(f"{batch}: {len(cases)} cases x {len(configs)} configurations x {args.repeat} runs")


# --- run -----------------------------------------------------------------------------------------


def run_dir(batch: Path, skill: str, case: dict, config: str, k: int) -> Path:
    return batch / skill / f"case-{case['id']}-{case['name']}" / config / f"run-{k}"


def harness(batch: Path) -> Path:
    # The batch's frozen copy, so that editing the checkout never changes a batch already created.
    return batch / "evals" / "harness"


def run_complete(run: Path) -> bool:
    # run-stats.json is written last, so a run that stopped before the end is run again.
    return (run / "transcript.md").is_file() and (run / "run-stats.json").is_file()


def run_env(batch: Path, run: Path, case: dict) -> dict:
    fixture = batch / "evals" / "fixtures" / case["fixture"]["project"]
    return {
        **os.environ,
        # Git reads only the run's own global config, and never finds a repository above the run.
        "GIT_CONFIG_GLOBAL": str(run / "gitconfig"),
        "GIT_CEILING_DIRECTORIES": str(run),
        "PATH": f"{harness(batch) / 'bin'}:{os.environ['PATH']}",
        "EVAL_RUN_DIR": str(run),
        "TMPDIR": str(run / "tmp"),
        # The jobs that the gh stand-in answers with. Without it, the stand-in answers nothing.
        **({"EVAL_CI": str(fixture / case["ci"])} if "ci" in case else {}),
    }


def stage(batch: Path, run: Path, case: dict, env: dict) -> None:
    """Build the run's project: one commit per fixture layer, pushed to a local bare origin."""
    fixture = batch / "evals" / "fixtures" / case["fixture"]["project"]
    settings = json.loads((fixture / "fixture.json").read_text())
    project, origin = run / "workdir" / "project", run / "workdir" / "origin.git"
    for folder in (project, run / "outputs", run / "evidence", run / "tmp"):
        folder.mkdir(parents=True)
    (run / "gitconfig").write_text(
        "[user]\n\tname = Robin Park\n\temail = robin@example.invalid\n"
        "[init]\n\tdefaultBranch = main\n"
    )
    git("init", "-q", "-b", "main", cwd=project, env=env)
    # Two commits a day, as steady work leaves them. The gh stand-in starts a CI run after each one.
    for n, layer in enumerate(case["fixture"]["layers"]):
        date = (FIRST_COMMIT + n * timedelta(hours=12)).isoformat()
        dated = {**env, "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date}
        shutil.copytree(fixture / layer, project, dirs_exist_ok=True)
        git("add", "-A", cwd=project, env=env)
        git("commit", "-q", "-m", settings["layers"][layer], cwd=project, env=dated)
    git("init", "-q", "--bare", "-b", "main", str(origin), env=env)
    git("remote", "add", "origin", str(origin), cwd=project, env=env)
    git("push", "-q", "-u", "origin", "main", cwd=project, env=env)
    with open(run / "setup.log", "w") as log:
        for command in settings.get("setup", []):
            subprocess.run(
                command,
                cwd=project,
                env=env,
                check=True,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
    for layer in case["fixture"].get("uncommitted", []):
        shutil.copytree(fixture / layer, project, dirs_exist_ok=True)
    # The grader compares the project that the run left with this state.
    (run / "evidence" / "git-before.md").write_text(git_state(project, origin, env))
    write_json(run / "case.json", {"name": case["name"], "prompt": case["prompt"]})


def claude(prompt: str, cwd: Path, env: dict, log: Path, meta: dict) -> dict:
    """One non-interactive session. --safe-mode keeps the operator's own instructions, hooks, memory,
    plugins, and MCP servers out of it, and keeps the login. It also keeps the operator's effort
    setting, so --effort pins the batch's own."""
    start = datetime.now(UTC)
    with open(log, "w") as out, open(log.with_suffix(".err"), "w") as err:
        rc = subprocess.run(
            [
                "claude",
                "-p",
                prompt,
                "--model",
                meta["model"],
                "--effort",
                meta["effort"],
                "--safe-mode",
                "--dangerously-skip-permissions",
                "--no-session-persistence",
                "--output-format",
                "stream-json",
                "--verbose",
            ],
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err,
            check=False,
        ).returncode
    secs = int((datetime.now(UTC) - start).total_seconds())
    events = read_events(log)
    result = next((e for e in reversed(events) if e.get("type") == "result"), {})
    return {
        "rc": rc,
        "secs": secs,
        "cost_usd": result.get("total_cost_usd"),
        "models": sorted(result.get("modelUsage", {})),
    }


def read_events(log: Path) -> list[dict]:
    events = []
    for line in log.read_text().splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass  # a session killed mid-line leaves a partial last line
    return events


def capture_tool_calls(run: Path) -> None:
    """List every tool call of the runner session with its input and its result, its subagents'
    included, so that a grader does not rely on the runner's own account."""
    lines = [
        "# Tool calls of the runner session",
        "",
        (
            f"The session started in `{run / 'workdir' / 'project'}`. Each call gives its input, then"
            " its result. A call made by a subagent names the call that started it."
        ),
        "",
    ]
    n = 0
    for event in read_events(run / "runner.jsonl"):
        if event.get("type") not in ("assistant", "user"):
            continue
        content = event["message"].get("content", [])
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_use":
                n += 1
                parent = event.get("parent_tool_use_id")
                lines += [
                    f"## {n}. {block['name']} `{block['id']}`"
                    + (f", in subagent of `{parent}`" if parent else ""),
                    "",
                    json.dumps(block["input"], indent=1, ensure_ascii=False),
                    "",
                ]
            elif block.get("type") == "tool_result":
                result = block.get("content", "")
                if isinstance(result, list):
                    result = "\n".join(part.get("text", "") for part in result)
                lines += [f"### Result of `{block['tool_use_id']}`", "", result, ""]
    (run / "evidence" / "tool-calls.md").write_text("\n".join(lines))


def git_state(project: Path, origin: Path, env: dict) -> str:
    sections = [
        (["status", "--porcelain", "--untracked-files=all"], project),
        (["branch", "-a", "-vv"], project),
        (["stash", "list"], project),
        (["log", "--all", "--decorate", "--name-status"], project),
        (["for-each-ref"], origin),
        # Every change since the staged commit, committed by the run or not.
        (["diff", "origin/main"], project),
    ]
    parts = []
    for command, cwd in sections:
        r = subprocess.run(
            ["git", *command], cwd=cwd, env=env, capture_output=True, text=True, check=False
        )
        title = f"git {' '.join(command)} ({cwd.name})"
        parts.append(f"## {title}\n\n```\n{r.stdout}{r.stderr}```\n")
    return "\n".join(parts)


def capture_check(batch: Path, run: Path, case: dict, env: dict) -> None:
    """Run the fixture's checks on the project that the run left."""
    fixture = batch / "evals" / "fixtures" / case["fixture"]["project"]
    parts = []
    for command in json.loads((fixture / "fixture.json").read_text())["check"]:
        r = subprocess.run(
            command,
            cwd=run / "workdir" / "project",
            env={**env, "NO_COLOR": "1"},
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        parts.append(f"## {' '.join(command)}\n\nExit code {r.returncode}\n\n```\n{r.stdout}```\n")
    (run / "evidence" / "check.md").write_text("\n".join(parts))


def run_job(batch: Path, meta: dict, skill: str, case: dict, config: str, k: int) -> str:
    """Run one case and grade it. Work that is already on disk is not done again."""
    run = run_dir(batch, skill, case, config, k)
    tag = f"{skill} case-{case['id']} {config} run-{k}"
    done = []
    if not run_complete(run):
        if run.exists():
            shutil.rmtree(run)
        run.mkdir(parents=True)
        env = run_env(batch, run, case)
        stage(batch, run, case, env)
        project, origin = run / "workdir" / "project", run / "workdir" / "origin.git"
        prompt = (
            f"Read the brief at {harness(batch) / 'runner.md'} completely with the Read tool and "
            f"follow it exactly. RUN_DIR={run} SKILL={skill} "
            f"SKILLS={batch / f'snap-{config}' / SKILLS}"
        )
        stats = claude(prompt, project, env, run / "runner.jsonl", meta)
        capture_tool_calls(run)
        # Before the checks, which can write files into the project.
        (run / "evidence" / "git-after.md").write_text(git_state(project, origin, env))
        capture_check(batch, run, case, env)
        write_json(run / "run-stats.json", stats)
        done.append(f"run {tag} {stats}")
    if run_complete(run) and not (run / "grading.json").is_file():
        prompt = (
            f"Read the brief at {harness(batch) / 'grader.md'} completely with the Read tool and "
            f"follow it exactly. CASES={batch / 'evals' / skill / 'cases.json'} "
            f"CASE_ID={case['id']} CONFIG={config} RUN_DIR={run}"
        )
        stats = claude(prompt, run, dict(os.environ), run / "grader.jsonl", meta)
        write_json(run / "grader-stats.json", stats)
        done.append(f"grade {tag} {stats}")
    return "\n".join(done) or f"skip {tag}"


def cmd_run(args) -> None:
    batch = args.batch.resolve()
    meta = json.loads((batch / "batch.json").read_text())
    selectors = [f"{c['skill']}:{c['id']}" for c in meta["cases"]]
    with ThreadPoolExecutor(args.jobs) as pool:
        futures = [
            pool.submit(run_job, batch, meta, skill, case, config, k)
            for skill, case in load_cases(batch / "evals", selectors)
            for config in meta["configs"]
            for k in range(1, meta["repeat"] + 1)
        ]
        for future in futures:
            print(future.result(), flush=True)
    cmd_summary(args)


# --- summary -------------------------------------------------------------------------------------


def cmd_summary(args) -> None:
    batch = args.batch.resolve()
    meta = json.loads((batch / "batch.json").read_text())
    configs = list(meta["configs"])
    lines = [
        f"# Eval batch {batch.name}",
        "",
        "Configurations: "
        + ", ".join(f"`{n}` = {sha[:12]}" for n, sha in meta["configs"].items())
        + f". {meta['repeat']} runs per case and configuration, on {meta['model']} at effort"
        f" {meta['effort']}.",
        "",
        "Each cell gives the assertions passed of each run.",
        "",
        "| Case | " + " | ".join(configs) + " |",
        "|---|" + "---|" * len(configs),
    ]
    failed = []
    missing = 0
    cost = 0.0
    for entry in meta["cases"]:
        cells = []
        for config in configs:
            scores = []
            for k in range(1, meta["repeat"] + 1):
                run = run_dir(batch, entry["skill"], entry, config, k)
                for stats in ("run-stats.json", "grader-stats.json"):
                    if (run / stats).is_file():
                        cost += json.loads((run / stats).read_text())["cost_usd"] or 0
                if not (run / "grading.json").is_file():
                    scores.append("not graded")
                    missing += 1
                    continue
                grades = json.loads((run / "grading.json").read_text())["expectations"]
                scores.append(f"{sum(g['passed'] for g in grades)}/{len(grades)}")
                failed += [
                    f"- {entry['skill']} {entry['id']}, {config} run {k}: {g['text']}\n"
                    f"  Evidence: {g['evidence']}"
                    for g in grades
                    if not g["passed"]
                ]
            cells.append(", ".join(scores))
        name = f"{entry['skill']} {entry['id']} {entry['name']}"
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    lines += ["", f"Cost by the sessions' own count, at list prices: {cost:.2f} USD."]
    if failed:
        lines += ["", "## Failed assertions", "", *failed]
    if missing:
        lines += ["", f"Incomplete: {missing} runs are not graded."]
    text = "\n".join(lines) + "\n"
    (batch / "results.md").write_text(text)
    print(text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    new = sub.add_parser("new", help="create a batch")
    new.add_argument("batch", type=Path)
    new.add_argument("--config", action="append", required=True, help="NAME=REF, repeatable")
    new.add_argument("--cases", action="append", required=True, help="SKILL or SKILL:1,3")
    new.add_argument("--repeat", type=int, default=1, help="runs of each case and configuration")
    new.add_argument("--model", default="sonnet", help="model of every runner and grader session")
    new.add_argument("--effort", default="high", help="effort of every runner and grader session")
    new.set_defaults(func=cmd_new)

    run = sub.add_parser("run", help="run and grade every case of a batch that is not done")
    run.add_argument("batch", type=Path)
    run.add_argument("--jobs", type=int, required=True, help="sessions at once")
    run.set_defaults(func=cmd_run)

    summary = sub.add_parser("summary", help="write results.md from the gradings on disk")
    summary.add_argument("batch", type=Path)
    summary.set_defaults(func=cmd_summary)

    args = parser.parse_args()
    if args.command != "new":
        # A batch runs and summarizes on its own frozen harness, never on the checkout's.
        frozen = (harness(args.batch) / "eval.py").resolve()
        if Path(__file__).resolve() != frozen:
            os.execv(sys.executable, [sys.executable, str(frozen), *sys.argv[1:]])
    args.func(args)


if __name__ == "__main__":
    main()
