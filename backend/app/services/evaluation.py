"""Automated assessment: run every test case through the execution service and score the result.

Scoring is done server-side. Hidden test cases are executed but their inputs, expected outputs
and the student's actual output are never placed in the result.
"""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Callable

from app.services.code_execution import ExecResult, ExecutionServiceError, execute


def normalize_output(text: str) -> str:
    """Ignore trailing whitespace on each line and trailing blank lines."""
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


@dataclass
class CaseSpec:
    input_data: str
    expected_output: str
    is_hidden: bool
    points: int


@dataclass
class CaseResult:
    index: int
    hidden: bool
    passed: bool
    status: str
    points: int
    input: str | None = None
    expected: str | None = None
    actual: str | None = None


@dataclass
class Evaluation:
    status: str
    score: int
    passed_tests: int
    total_tests: int
    results: list[CaseResult] = field(default_factory=list)
    compile_output: str = ""
    error_output: str = ""
    message: str = ""


Runner = Callable[[str, str], ExecResult]


def evaluate(
    runtime_identifier: str,
    source_code: str,
    cases: list[CaseSpec],
    passing_score: int,
    time_limit: float,
    memory_limit_kb: int,
    runner: Runner | None = None,
) -> Evaluation:
    """`runner(source, stdin) -> ExecResult` is injectable for tests; default calls the execution service."""
    if runner is None:
        def runner(src: str, stdin: str) -> ExecResult:  # type: ignore[misc]
            return execute(runtime_identifier, src, stdin, time_limit, memory_limit_kb)

    total = len(cases)
    if total == 0:
        raise ValueError("Exercise has no test cases")

    with ThreadPoolExecutor(max_workers=min(4, total)) as pool:
        execs = list(pool.map(lambda c: runner(source_code, c.input_data), cases))

    results: list[CaseResult] = []
    compile_output = ""
    error_output = ""
    earned = possible = passed_count = 0
    for i, (case, ex) in enumerate(zip(cases, execs), start=1):
        possible += case.points
        ok = ex.status == "ok" and normalize_output(ex.stdout) == normalize_output(case.expected_output)
        if ok:
            earned += case.points
            passed_count += 1
            status = "passed"
        elif ex.status == "ok":
            status = "incorrect_output"
        else:
            status = ex.status
        if ex.status == "compilation_error" and not compile_output:
            compile_output = ex.compile_output or ex.stderr
        if not case.is_hidden and ex.status in ("runtime_error", "memory_limit_exceeded") and not error_output:
            error_output = ex.stderr
        r = CaseResult(index=i, hidden=case.is_hidden, passed=ok, status=status, points=case.points)
        if not case.is_hidden:
            r.input, r.expected, r.actual = case.input_data, case.expected_output, ex.stdout
        results.append(r)

    score = round(100 * earned / possible) if possible else 0
    statuses = {r.status for r in results}
    if "compilation_error" in statuses:
        status, score = "compilation_error", 0
    elif "internal_error" in statuses:
        raise ExecutionServiceError("Execution service reported an internal error")
    elif score >= passing_score and passed_count > 0:
        status = "passed"
    elif "time_limit_exceeded" in statuses:
        status = "time_limit_exceeded"
    elif statuses & {"runtime_error", "memory_limit_exceeded"} and "incorrect_output" not in statuses:
        status = "runtime_error"
    else:
        status = "failed"

    messages = {
        "passed": "All required tests passed. Great work!",
        "compilation_error": "Your code did not compile. Fix the errors shown and submit again.",
        "time_limit_exceeded": "Your program took too long on at least one test (time limit exceeded).",
        "runtime_error": "Your program crashed while running a test.",
        "failed": "Some tests did not pass. Check the failed tests, revise your code, and submit again.",
    }
    return Evaluation(
        status=status, score=score, passed_tests=passed_count, total_tests=total, results=results,
        compile_output=compile_output, error_output=error_output, message=messages[status],
    )
