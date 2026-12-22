#!/bin/sh
# Check the manifests, the scripts, and the eval cases. Needs uv.
set -eu
cd "$(dirname "$0")/.."

git ls-files '*.json' | while IFS= read -r file; do
	uv run --no-project python -m json.tool "$file" >/dev/null || {
		printf 'not valid JSON: %s\n' "$file" >&2
		exit 1
	}
done

uvx --from shellcheck-py==0.11.0.1 shellcheck scripts/*.sh
uvx ruff@0.17.4 check evals/harness evals/harness/bin/gh
uvx ruff@0.17.4 format --check --line-length 100 evals/harness evals/harness/bin/gh

# Each eval case names layers and files that its fixture has.
uv run --no-project python - <<'PY'
import json
from pathlib import Path

evals = Path("evals")
for path in sorted(evals.glob("*/cases.json")):
    suite = json.loads(path.read_text())
    assert suite["skill"] == path.parent.name, path
    assert Path("plugins/valdev/skills", suite["skill"], "SKILL.md").is_file(), path
    ids = [case["id"] for case in suite["cases"]]
    assert len(ids) == len(set(ids)), f"{path}: two cases with one id"
    for case in suite["cases"]:
        fixture = evals / "fixtures" / case["fixture"]["project"]
        messages = json.loads((fixture / "fixture.json").read_text())["layers"]
        for layer in case["fixture"]["layers"]:
            assert layer in messages, f"{path} {case['id']}: no commit message for {layer}"
        for name in case["fixture"]["layers"] + case["fixture"].get("uncommitted", []):
            assert (fixture / name).is_dir(), f"{path} {case['id']}: no layer {name}"
        if "ci" in case:
            assert (fixture / case["ci"]).is_file(), f"{path} {case['id']}: no {case['ci']}"
print("eval cases: ok")
PY
