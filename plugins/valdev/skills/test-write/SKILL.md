---
name: test-write
description: Write or rewrite tests so that each one proves a behavior that must not break, at the cheapest level that can prove it. Use when the owner asks to write or add tests, to test a change or a fix, to rewrite, shrink, or clean up the tests of a module, or to carry out the cut plan of a test audit. Also use before adding a test to any change.
---

# test-write

Write the few tests that a piece of code needs, and no others. A test earns its place by failing when a behavior that matters breaks. Every other test costs time on each run, breaks on harmless changes, and hides the tests that matter. A good test is simple enough to check by reading it.

## Rules

1. **Test a behavior that must not break.** A behavior is something the code does for its caller or its user. It must not break when its silent break would cost a user, money, data, or access. The name of the test states the behavior. Code without such a behavior gets no test.
2. **Use the cheapest level that can fail for the right reason.** A behavior proven at one level is not proven again at a dearer one.

   | The behavior is | Test it |
   |---|---|
   | a rule of logic or of data | by calling the function, with nothing replaced |
   | what a component shows and does | by rendering it and acting as a user does: find an element by its role and name, click, type |
   | a rule that the database enforces, such as a constraint, a query, or a transaction | against the real database |
   | a journey across pages that must work | as one end-to-end test |

3. **Assert on results and state.** Compare with a value that the test states. An assertion on the calls of a mock proves how the code works, not what it does. An equality between two computed values passes when both are wrong or both are empty.
4. **Replace only what leaves the process:** the network, the clock, randomness, a remote or paid service. Everything else is the project's real code. When a test needs many replacements, it is at the wrong level or the code under test does too much: say so in the reply.
5. **Write one property in place of many examples.** A rule that holds for every input, such as a round trip or an invariant, is one property, written with the property library that the project has. Inputs that follow one path are one table of cases, not one test for each.
6. **Write no assertion that cannot fail.** No assertion inside a condition or a loop that may not run. No assertion on a snapshot of a whole tree, on source text, on the structure of markup, or on class names. No check that a value merely exists.
7. **Keep the test plain.** The data, the action, and the expected value stand in the test itself. No logic in a test, no helper that hides the assertion, and no setup that only some of the tests need.

## Steps

### 1. Read

Read the project's instructions for agents, and the reference file for the project's language in `references/`. For a rewrite, read the cut plan when there is one: `test-audit` writes it to `.local/test-audit/`. Before you change anything in a rewrite, measure the module's tests: the number of test files, the number of tests, and the time.

### 2. List the behaviors

List the behaviors that must not break, one line for each: the behavior, and where it lives as `file:function`. For a change, they are what the change must do. For a rewrite, take the list of the cut plan. Without a cut plan, make the list from the source before you open the old tests, so that the old tests cannot anchor it.

### 3. Write the tests

Write one test for each behavior, by the rules. With a cut plan, carry out its verdicts: a test with the verdict "keep" stays as it is, and the behavior that it proves gets no new test. Use the project's own test command, read from its instructions for agents, its package or project file, and its CI workflow. While you write a test, run that test alone.

When a new test fails against unchanged code, either the code has a defect or you misread the behavior. Report it. Do not bend the test until it passes.

### 4. Watch each test fail

A test that has never failed is not known to test anything. For each test, break its behavior with one small edit of the code under test, and run that test alone. It must fail on its assertion, with a message that names the expected value and the actual one, not on an import or a type error. Undo the edit before any other step. When a test passes against the break, make sure first that the run used the broken code: a build, a running service, or a cache can hold the old code. When it did not, run the test again against the broken code. A test that passes against the broken code proves nothing: fix the test and break the code again.

A test that you wrote before the code and saw fail for the right reason has passed this step.

The break is the only change that you make to the code under test, unless the request asks for more.

### 5. Finish a rewrite

Delete the tests that the new ones replace, and the tests that the cut plan deletes, in the same change. Measure the module's tests again, with the same command on the same machine as in step 1.

### 6. Reply

Run the tests of the module once more. Then give:

- each behavior, the test that proves it, the break that made it fail, and the failure message;
- for a rewrite, the files deleted and the numbers before and after;
- what you did not verify, and why.
