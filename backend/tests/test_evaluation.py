"""Scoring logic tests. They use an injected fake runner, so no execution service is needed."""
import pytest

from app.services.code_execution import ExecResult, ExecutionServiceError
from app.services.evaluation import CaseSpec, evaluate, normalize_output


def ok(out: str) -> ExecResult:
    return ExecResult("ok", out, "", "", 0.01, 1000)


def cases(n_visible=1, n_hidden=2):
    out = [CaseSpec("1 2", "3", False, 1)] * n_visible + [CaseSpec("4 5", "9", True, 1)] * n_hidden
    return out


def make_runner(mapping):
    def runner(src, stdin):
        return mapping(stdin)
    return runner


def test_normalize_ignores_trailing_whitespace():
    assert normalize_output("a  \r\nb\n\n\n") == "a\nb"


def test_all_pass():
    ev = evaluate("python", "x", cases(), 100, 5, 128000,
                  runner=make_runner(lambda i: ok("3\n" if i == "1 2" else "9")))
    assert ev.status == "passed" and ev.score == 100 and ev.passed_tests == ev.total_tests == 3


def test_partial_score_below_passing():
    ev = evaluate("python", "x", cases(1, 3), 100, 5, 128000,
                  runner=make_runner(lambda i: ok("3" if i == "1 2" else "wrong")))
    assert ev.status == "failed" and ev.score == 25 and ev.passed_tests == 1


def test_passing_score_threshold_respected():
    results = iter([ok("3"), ok("9"), ok("9"), ok("nope")])
    ev = evaluate("python", "x", cases(1, 3), 70, 5, 128000, runner=lambda s, i: next(results))
    assert ev.score == 75 and ev.status == "passed"


def test_hidden_cases_never_leak_data():
    ev = evaluate("python", "x", cases(1, 2), 100, 5, 128000, runner=make_runner(lambda i: ok("secret-actual")))
    for r in ev.results:
        if r.hidden:
            assert r.input is None and r.expected is None and r.actual is None
        else:
            assert r.input is not None and r.expected is not None


def test_compile_error_scores_zero_and_reports_output():
    bad = ExecResult("compilation_error", "", "", "line 1: error", None, None)
    ev = evaluate("java", "x", cases(), 100, 5, 128000, runner=make_runner(lambda i: bad))
    assert ev.status == "compilation_error" and ev.score == 0 and "error" in ev.compile_output


def test_time_limit_exceeded():
    tle = ExecResult("time_limit_exceeded", "", "", "", 5.0, None)
    ev = evaluate("python", "x", cases(), 100, 5, 128000, runner=make_runner(lambda i: tle))
    assert ev.status == "time_limit_exceeded"


def test_runtime_error_stderr_only_from_visible_cases():
    err = ExecResult("runtime_error", "", "Traceback: boom", "", 0.0, None)
    ev = evaluate("python", "x", [CaseSpec("", "1", True, 1)], 100, 5, 128000, runner=make_runner(lambda i: err))
    assert ev.status == "runtime_error" and ev.error_output == ""
    ev2 = evaluate("python", "x", [CaseSpec("", "1", False, 1)], 100, 5, 128000, runner=make_runner(lambda i: err))
    assert "boom" in ev2.error_output


def test_internal_error_surfaces_as_service_error():
    bad = ExecResult("internal_error", "", "", "", None, None)
    with pytest.raises(ExecutionServiceError):
        evaluate("python", "x", cases(), 100, 5, 128000, runner=make_runner(lambda i: bad))


def test_points_weighting():
    cs = [CaseSpec("a", "1", False, 3), CaseSpec("b", "2", True, 1)]
    ev = evaluate("python", "x", cs, 100, 5, 128000, runner=make_runner(lambda i: ok("1" if i == "a" else "0")))
    assert ev.score == 75
