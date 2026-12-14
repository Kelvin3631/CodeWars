"""Code execution entry point.

EXECUTOR=auto   (default) run on this machine if the language toolchain is installed, otherwise use the
                remote Judge0 service when JUDGE0_URL is set, otherwise report the language as unavailable.
EXECUTOR=local  local only.   EXECUTOR=judge0  remote only.
Student code is never exec()'d inside the API process itself.
"""
import base64
import time
from dataclasses import dataclass

import httpx

from app.config import get_settings

# runtime_identifier -> Judge0 CE 1.13.x language id. Add a language here (and in the DB) to support it.
JUDGE0_LANGUAGE_IDS: dict[str, int] = {
    "java": 62,        # OpenJDK 13 (file must declare `public class Main`)
    "python": 71,      # Python 3.8
    "cpp": 54,         # GCC 9.2
    "csharp": 51,      # Mono 6.6
    "javascript": 63,  # Node.js 12
    "php": 68,         # PHP 7.4
}

STATUS_ACCEPTED = 3
STATUS_TLE = 5
STATUS_COMPILE_ERROR = 6
MAX_OUTPUT_CHARS = 20_000


class ExecutionServiceError(Exception):
    """The execution service is unreachable or returned an unusable response."""


class RuntimeUnavailable(ExecutionServiceError):
    """No way to run this language right now (toolchain missing and no remote service configured)."""


def route_for(runtime: str) -> str | None:
    """Where would `runtime` run? 'local', 'remote' or None (unavailable)."""
    from app.services.local_runner import local_available
    s = get_settings()
    mode = (s.executor or "auto").lower()
    remote_ok = bool(s.judge0_url) and runtime in JUDGE0_LANGUAGE_IDS
    if mode == "local":
        return "local" if local_available(runtime) else None
    if mode == "judge0":
        return "remote" if remote_ok else None
    if local_available(runtime):
        return "local"
    return "remote" if remote_ok else None


def availability() -> dict[str, dict]:
    """{runtime: {available: bool, via: 'local'|'remote'|None}} for every supported language."""
    out = {}
    for rt in JUDGE0_LANGUAGE_IDS:
        via = route_for(rt)
        out[rt] = {"available": via is not None, "via": via}
    return out


@dataclass
class ExecResult:
    status: str  # ok | compilation_error | runtime_error | time_limit_exceeded | memory_limit_exceeded | internal_error
    stdout: str
    stderr: str
    compile_output: str
    time: float | None
    memory: int | None


def _b64(s: str) -> str:
    return base64.b64encode(s.encode("utf-8")).decode("ascii")


def _unb64(s: str | None) -> str:
    if not s:
        return ""
    try:
        return base64.b64decode(s).decode("utf-8", errors="replace")[:MAX_OUTPUT_CHARS]
    except Exception:
        return ""


def _map_status(status_id: int, stderr: str) -> str:
    if status_id == STATUS_ACCEPTED:
        return "ok"
    if status_id == STATUS_TLE:
        return "time_limit_exceeded"
    if status_id == STATUS_COMPILE_ERROR:
        return "compilation_error"
    if status_id in (7, 8, 9, 10, 11, 12, 14):
        # Judge0 reports memory overuse as a runtime error (e.g. SIGSEGV / killed)
        if "memory" in stderr.lower() or "MemoryError" in stderr or "OutOfMemory" in stderr:
            return "memory_limit_exceeded"
        return "runtime_error"
    return "internal_error"


def execute(
    runtime_identifier: str,
    source_code: str,
    stdin: str = "",
    time_limit: float = 5.0,
    memory_limit_kb: int = 128000,
    client: httpx.Client | None = None,
) -> ExecResult:
    s = get_settings()
    via = route_for(runtime_identifier)
    if via is None:
        raise RuntimeUnavailable(f"{runtime_identifier} is not available on this server")
    if via == "local":
        from app.services.local_runner import run_local
        r = run_local(runtime_identifier, source_code, stdin, float(time_limit), int(memory_limit_kb))
        return ExecResult(r["status"], r["stdout"], r["stderr"], r["compile_output"], r["time"], r["memory"])
    lang_id = JUDGE0_LANGUAGE_IDS.get(runtime_identifier)
    if lang_id is None:
        raise ExecutionServiceError(f"Unsupported runtime: {runtime_identifier}")
    headers = {"Content-Type": "application/json"}
    if s.judge0_auth_token:
        headers["X-Auth-Token"] = s.judge0_auth_token
    if s.judge0_rapidapi_key:
        headers["X-RapidAPI-Key"] = s.judge0_rapidapi_key
        headers["X-RapidAPI-Host"] = s.judge0_rapidapi_host
    payload = {
        "source_code": _b64(source_code),
        "language_id": lang_id,
        "stdin": _b64(stdin or ""),
        "cpu_time_limit": float(time_limit),
        "wall_time_limit": float(time_limit) * 2,
        "memory_limit": int(memory_limit_kb),
        "enable_network": False,
    }
    base = s.judge0_url.rstrip("/")
    params = {"base64_encoded": "true", "fields": "*"}
    owns = client is None
    client = client or httpx.Client(timeout=httpx.Timeout(float(time_limit) * 4 + 10))
    try:
        # Create without wait=true (many hosted instances disable it), then poll for the result.
        r = client.post(f"{base}/submissions", params=params, json=payload, headers=headers)
        r.raise_for_status()
        created = r.json()
        token = created.get("token")
        data = created
        deadline = time.monotonic() + float(time_limit) * 4 + 15
        while token and (data.get("status") or {}).get("id", 1) in (1, 2):  # in queue / processing
            if time.monotonic() > deadline:
                raise ExecutionServiceError("Code execution service timed out")
            time.sleep(0.5)
            g = client.get(f"{base}/submissions/{token}", params=params, headers=headers)
            g.raise_for_status()
            data = g.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise ExecutionServiceError("Code execution service is unavailable") from exc
    finally:
        if owns:
            client.close()
    status_id = (data.get("status") or {}).get("id", 13)
    stderr = _unb64(data.get("stderr"))
    t = data.get("time")
    return ExecResult(
        status=_map_status(status_id, stderr),
        stdout=_unb64(data.get("stdout")),
        stderr=stderr,
        compile_output=_unb64(data.get("compile_output")),
        time=float(t) if t is not None else None,
        memory=data.get("memory"),
    )
