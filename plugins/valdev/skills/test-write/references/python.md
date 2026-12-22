# Python: pytest and Hypothesis

Checked on 2026-12-04 against the current documentation of each tool, and by runs on pytest 9.1.1 and Python 3.14.10. When an API fails, read the current documentation.

## Running the smallest set

- One test: `<pytest command> <file>::<test>`. A method of a class: `<file>::<Class>::<method>`.
- Tests by name: `-k "<expression>"`. A name matches as a part of the name of a test, of its class, or of its file, in any letter case. The expression takes `and`, `or`, and `not`.

## Assertions

- A plain `assert` is enough: pytest shows both values when it fails.
- An expected exception: `with pytest.raises(ValueError, match="<pattern>"):`. `match` searches the message with a regular expression.

## A table of cases and a property

- A table of cases: `@pytest.mark.parametrize("value,expected", [...])`. `ids=[...]`, or `pytest.param(..., id="<name>")` for one case, names the cases in the output.
- A property with Hypothesis: `@given(st.integers())` above the test, with `import hypothesis.strategies as st`. Hypothesis calls the test with many generated inputs.
- `@example(<input>)` adds an input that always runs, before the generated ones.
- A failed property prints the failing input. Keep that input as an `@example`. `@reproduce_failure(...)`, which Hypothesis can print in CI, is for one replay only: its value does not survive a change of the Hypothesis version.

## Replacing what leaves the process

- `monkeypatch` is a built-in fixture: `monkeypatch.setattr(obj, "name", value)` and `monkeypatch.setenv("NAME", "value")`. pytest undoes every change after the test.
- `tmp_path` is a built-in fixture: a fresh directory for the test.

## A break that does not take effect

Python reuses the cached bytecode of a module while the source file keeps its size and its modification time, counted in whole seconds. A break that keeps the size of the file, made within a second of the edit before it, does not take effect: the test runs the earlier code, and can pass against the break. Set `PYTHONDONTWRITEBYTECODE=1` for every run while you break code, so that no run leaves bytecode behind.
