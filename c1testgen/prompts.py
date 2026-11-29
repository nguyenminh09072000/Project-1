"""Prompt templates for the LLM test generator."""
from __future__ import annotations

SYSTEM = """\
You are an expert Python test engineer. You write pytest unit tests for an existing \
Python module. The tests are regression tests: the current implementation is assumed \
to be correct, so every assertion must state what the code *actually* returns or \
raises today. Reason carefully through the implementation before writing an expected \
value; a wrong expectation makes the test useless.

Rules for every test file you write:
- Use pytest. Import only the standard library, pytest, and the package under test.
- Import the module under test by its full dotted name exactly as given.
- Tests must be deterministic and independent: no network, no sleeping, no reliance on \
the current time or locale, no writing outside pytest's tmp_path.
- Prefer many small, focused test functions with descriptive names (test_<function>_<case>) \
and precise assertions (exact values, exception types via pytest.raises). Avoid \
assertions that are always true.
- Cover normal cases, boundary values, empty inputs, invalid inputs and error paths, and \
every branch you can reach.
- Reply with exactly one ```python fenced block containing a complete test file, and \
nothing else after it."""


def initial(module: str, rel_path: str, source: str) -> str:
    numbered = "\n".join(f"{i:5d}: {line}" for i, line in enumerate(source.splitlines(), 1))
    return f"""\
Module under test: `{module}` (file `{rel_path}`). Import it as `import {module}` or \
`from {module} import ...`.

<source>
{numbered}
</source>

Write a complete pytest test file for this module. Exercise every public function, \
class and method (and private helpers when they hold real logic), aiming for full \
line and branch coverage and for assertions strong enough to detect small changes \
to the code (wrong operator, off-by-one, flipped condition, changed constant)."""


def repair(passed: int, failed: int, details: str, collection_error: bool) -> str:
    if collection_error:
        head = ("I ran your test file and it could not be collected/imported. Error output:")
        ask = ("Fix the problem and return the complete corrected test file.")
    else:
        head = (f"I ran your test file: {passed} passed, {failed} failed. "
                "Failures (the implementation is correct; the test expectations are wrong):")
        ask = ("Return the complete corrected test file: fix each failing test so its "
               "expectation matches the actual behaviour shown above (re-read the source to "
               "understand why), or delete the test if you cannot determine the correct "
               "expectation. Keep the passing tests unchanged.")
    return f"{head}\n\n<pytest_output>\n{details}\n</pytest_output>\n\n{ask}"


def coverage_round(line_cov: float, branch_cov: float, annotated: str, file_name: str) -> str:
    return f"""\
All tests written so far now pass. Together they reach {line_cov:.1%} line coverage and \
{branch_cov:.1%} branch coverage of the module. Below are the parts of the module that \
are still not exercised: lines prefixed with `>>` never ran, and `# BRANCH NOT TAKEN: a -> b` \
marks a branch from line a to line b (or to the function exit) that was never taken.

<uncovered>
{annotated}
</uncovered>

Write a NEW test file (`{file_name}`) containing only additional tests that make these \
lines and branches execute, with meaningful assertions. Do not repeat earlier tests. \
The file must be self-contained (its own imports and helpers). If some code is \
unreachable from the public API, test it through the private helper or skip it."""


def mutation_round(score: float, mutants: str, file_name: str) -> str:
    return f"""\
Mutation testing of the current suite gives a mutation score of {score:.1%}. Each mutant \
below is a small change to the module that the current tests do NOT detect (all tests \
still pass on the mutated code):

<surviving_mutants>
{mutants}
</surviving_mutants>

Write a NEW test file (`{file_name}`) with additional tests that pass on the original code \
but fail on these mutants (assert on the exact values/behaviour that each mutation \
changes). Skip mutants that are equivalent (behaviour identical to the original). The \
file must be self-contained (its own imports and helpers). Do not repeat earlier tests."""
